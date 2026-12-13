package instacart.mr;

import java.io.BufferedReader;
import java.io.IOException;
import java.net.URI;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.util.ArrayList;
import java.util.HashSet;
import java.util.List;
import java.util.Set;
import java.util.TreeSet;
import org.apache.hadoop.conf.Configured;
import org.apache.hadoop.fs.FileStatus;
import org.apache.hadoop.fs.Path;
import org.apache.hadoop.io.LongWritable;
import org.apache.hadoop.io.Text;
import org.apache.hadoop.mapreduce.FileSystemCounter;
import org.apache.hadoop.mapreduce.Job;
import org.apache.hadoop.mapreduce.Mapper;
import org.apache.hadoop.mapreduce.TaskCounter;
import org.apache.hadoop.mapreduce.lib.input.FileInputFormat;
import org.apache.hadoop.mapreduce.lib.output.FileOutputFormat;
import org.apache.hadoop.mapreduce.lib.reduce.LongSumReducer;
import org.apache.hadoop.util.Tool;
import org.apache.hadoop.util.ToolRunner;

/** Mỗi bậc Apriori là một job YARN. Bậc sau dùng kết quả bậc trước qua distributed cache. */
public class AprioriMR extends Configured implements Tool {
  private static final String LEVEL = "instacart.apriori.level";
  private static final String PREVIOUS_PARTS = "instacart.apriori.previous.parts";

  public static class AprioriMapper extends Mapper<LongWritable, Text, Text, LongWritable> {
    private static final LongWritable ONE = new LongWritable(1);
    private final Text key = new Text();
    private final Set<Integer> eligible = new HashSet<>();
    private final Set<String> previous = new HashSet<>();
    private int level;

    @Override
    protected void setup(Context context) throws IOException {
      level = context.getConfiguration().getInt(LEVEL, 1);
      int parts = context.getConfiguration().getInt(PREVIOUS_PARTS, 0);
      for (int index = 0; index < parts; index++) {
        try (BufferedReader reader =
            Files.newBufferedReader(java.nio.file.Path.of("previous_" + index), StandardCharsets.UTF_8)) {
          String line;
          while ((line = reader.readLine()) != null) {
            String itemset = line.split("\\t", 2)[0];
            if (level == 3) {
              previous.add(itemset);
            }
            for (String item : itemset.split(",")) {
              eligible.add(Integer.parseInt(item));
            }
          }
        }
      }
    }

    @Override
    protected void map(LongWritable offset, Text line, Context context)
        throws IOException, InterruptedException {
      String value = line.toString().trim();
      if (value.isEmpty()) {
        return;
      }
      Set<Integer> unique = new TreeSet<>();
      for (String token : value.split("\\s+")) {
        int item = Integer.parseInt(token);
        if (item < 0) {
          throw new IOException("idx phải không âm: " + item);
        }
        if (level == 1 || eligible.contains(item)) {
          unique.add(item);
        }
      }

      List<Integer> items = new ArrayList<>(unique);
      for (int left = 0; left < items.size(); left++) {
        int a = items.get(left);
        if (level == 1) {
          emit(context, Integer.toString(a));
          continue;
        }
        for (int middle = left + 1; middle < items.size(); middle++) {
          int b = items.get(middle);
          String prefix = pair(a, b);
          if (level == 2) {
            emit(context, prefix);
          } else if (previous.contains(prefix)) {
            for (int right = middle + 1; right < items.size(); right++) {
              int c = items.get(right);
              if (previous.contains(pair(a, c)) && previous.contains(pair(b, c))) {
                emit(context, prefix + "," + c);
              }
            }
          }
        }
      }
    }

    private static String pair(int first, int second) {
      return first + "," + second;
    }

    private void emit(Context context, String itemset) throws IOException, InterruptedException {
      key.set(itemset);
      context.write(key, ONE);
    }
  }

  public static class AprioriReducer extends MinCountReducer<Text> {}

  @Override
  public int run(String[] args) throws Exception {
    if (args.length != 4) {
      throw new IllegalArgumentException("Cần tham số: <input> <output> <min_count> <max_k>");
    }
    long minCount = Long.parseLong(args[2]);
    int maxK = Integer.parseInt(args[3]);
    if (minCount < 1 || maxK < 1 || maxK > 3) {
      throw new IllegalArgumentException("Cần min_count >= 1 và 1 <= max_k <= 3");
    }
    int reducers = getConf().getInt("mapreduce.job.reduces", 1);
    if (reducers < 1) {
      throw new IllegalArgumentException("Cần ít nhất một reducer");
    }

    Path output = new Path(args[1]);
    if (output.getFileSystem(getConf()).exists(output)) {
      throw new IOException("Thư mục kết quả đã tồn tại: " + output);
    }
    FileStatus[] previous = new FileStatus[0];
    long totalBytes = 0;
    long lastBytes = 0;
    for (int level = 1; level <= maxK; level++) {
      Path destination = new Path(output, "k=" + level);
      Job job = Job.getInstance(getConf(), "apriori-mr-k" + level);
      job.getConfiguration().setLong("instacart.min.count", minCount);
      job.getConfiguration().setInt(LEVEL, level);
      job.getConfiguration().setInt(PREVIOUS_PARTS, previous.length);
      for (int part = 0; part < previous.length; part++) {
        job.addCacheFile(URI.create(previous[part].getPath().toUri() + "#previous_" + part));
      }
      job.setJarByClass(AprioriMR.class);
      job.setMapperClass(AprioriMapper.class);
      job.setCombinerClass(LongSumReducer.class);
      job.setReducerClass(AprioriReducer.class);
      job.setNumReduceTasks(reducers);
      job.setOutputKeyClass(Text.class);
      job.setOutputValueClass(LongWritable.class);
      FileInputFormat.addInputPath(job, new Path(args[0]));
      FileOutputFormat.setOutputPath(job, destination);

      if (!job.waitForCompletion(true)) {
        return 1;
      }
      long rows = job.getCounters().findCounter(TaskCounter.REDUCE_OUTPUT_RECORDS).getValue();
      lastBytes = job.getCounters().findCounter("hdfs", FileSystemCounter.BYTES_WRITTEN).getValue();
      totalBytes += lastBytes;
      System.out.printf("k=%d job_id=%s n_itemsets=%d hdfs_bytes_written=%d%n", level, job.getJobID(), rows, lastBytes);
      if (rows == 0 || level == maxK) {
        break;
      }
      previous = destination.getFileSystem(getConf()).globStatus(new Path(destination, "part-r-*"));
      if (previous == null || previous.length == 0) {
        throw new IOException("Thiếu shard bậc k=" + level);
      }
    }
    System.out.printf("intermediate_hdfs_bytes=%d%n", totalBytes - lastBytes);
    return 0;
  }

  public static void main(String[] args) throws Exception {
    System.exit(ToolRunner.run(new AprioriMR(), args));
  }
}
