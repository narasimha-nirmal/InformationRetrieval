import java.io.IOException;
import java.util.*;
import org.apache.hadoop.conf.Configuration;
import org.apache.hadoop.fs.Path;
import org.apache.hadoop.io.Text;
import org.apache.hadoop.mapreduce.Job;
import org.apache.hadoop.mapreduce.Mapper;
import org.apache.hadoop.mapreduce.Reducer;
import org.apache.hadoop.mapreduce.lib.input.FileInputFormat;
import org.apache.hadoop.mapreduce.lib.output.FileOutputFormat;

public class BigramIndexing {
    private static final Set<String> allowedBigrams = new HashSet<>(Arrays.asList(
            "computer science", "information retrieval", "power politics", "los angeles", "bruce willis"
    ));
    public static class BigramMapper extends Mapper<Object, Text, Text, Text> {
        private Text emitKey = new Text();     
        private Text emitValue = new Text();   

        @Override
        public void map(Object key, Text value, Context context)
                throws IOException, InterruptedException {
            String docText = value.toString();
            int tabIDX = docText.indexOf('\t');
            if (tabIDX < 0)
                return; 
            String docID = docText.substring(0, tabIDX);
            String content = docText.substring(tabIDX + 1).toLowerCase().replaceAll("[^a-z\\s]+", " ");
            String[] words = content.trim().split("\\s+");
            if (words.length < 2)
                return;

            Map<String, Integer> bigramFrequencyMap = new HashMap<>();
            for (int i = 0; i < words.length - 1; i++) {
                String bigramPhrase = words[i] + " " + words[i + 1];
                if (allowedBigrams.contains(bigramPhrase)) {
                    String bigramKey = words[i] + "_" + words[i + 1];
                    bigramFrequencyMap.put(bigramKey, bigramFrequencyMap.getOrDefault(bigramKey, 0) + 1);
                }
            }
            for (Map.Entry<String, Integer> entry : bigramFrequencyMap.entrySet()) {
                emitKey.set(entry.getKey());
                emitValue.set(docID + ":" + entry.getValue());
                context.write(emitKey, emitValue);
            }
        }
    }

    public static class BigramReducer extends Reducer<Text, Text, Text, Text> {
        private Text reducerResult = new Text();

        @Override
        public void reduce(Text key, Iterable<Text> values, Context context)
                throws IOException, InterruptedException {
            Map<String, Integer> docCountMap = new HashMap<>();
            for (Text val : values) {
                String[] parts = val.toString().split(":");
                if (parts.length != 2)
                    continue; 
                String docID = parts[0];
                int count = Integer.parseInt(parts[1]);
                docCountMap.put(docID, docCountMap.getOrDefault(docID, 0) + count);
            }
            List<String> postings = new ArrayList<>();
            for (Map.Entry<String, Integer> entry : docCountMap.entrySet()) {
                postings.add(entry.getKey() + ":" + entry.getValue());
            }
            Collections.sort(postings);
            reducerResult.set(String.join(" ", postings));
            String cleanKey = key.toString().replace('_', ' ');//Clean key to display word properly
            context.write(new Text(cleanKey), reducerResult);
        }
    }

    public static void main(String[] args) throws Exception {
        if (args.length < 2) {
            System.err.println("Invalid number of arguments");
            System.exit(-1);
        }
        Configuration conf = new Configuration();
        Job bigramJob = Job.getInstance(conf, "Bigram Inverted Indexing");
        bigramJob.setJarByClass(BigramIndexing.class);
        bigramJob.setMapperClass(BigramMapper.class);
        bigramJob.setReducerClass(BigramReducer.class);
        bigramJob.setOutputKeyClass(Text.class);
        bigramJob.setOutputValueClass(Text.class);

        FileInputFormat.addInputPath(bigramJob, new Path(args[0]));
        FileOutputFormat.setOutputPath(bigramJob, new Path(args[1]));

        System.exit(bigramJob.waitForCompletion(true) ? 0 : 1);
    }
}


