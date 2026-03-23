import java.io.IOException;//Exception
import java.util.*;//For Hashmap

import org.apache.hadoop.conf.Configuration;//Config Params
import org.apache.hadoop.fs.Path;//FilePath
import org.apache.hadoop.io.Text;//Hadoop specific serializable string
import org.apache.hadoop.mapreduce.Job;
import org.apache.hadoop.mapreduce.Mapper;
import org.apache.hadoop.mapreduce.Reducer;
import org.apache.hadoop.mapreduce.lib.input.FileInputFormat;//File Location
import org.apache.hadoop.mapreduce.lib.output.FileOutputFormat;

public class UnigramIndexing {
//Input Key:Byte offset,Input Value:Line of text,Output Key:Unigram,Output Value:docID:count
    public static class UnigramMapper extends Mapper<Object, Text, Text, Text> {
        private Text emitKey = new Text();//unigram
        private Text emitValue = new Text();//docID:count

        @Override
        public void map(Object key, Text value, Context context)
                throws IOException, InterruptedException {//Called once for each input record
            String docText = value.toString();
            int tabIDX = docText.indexOf('\t');//Get docID
            if (tabIDX < 0)//If not found skip the line
                return;
            String docID = docText.substring(0, tabIDX);
            // Convert to lowercase and remove non-letter characters cleaning
            String content = docText.substring(tabIDX + 1).toLowerCase().replaceAll("[^a-z\\s]+", " ");
            String[] words = content.trim().split("\\s+");//Get words
            if (words.length == 0)
                return;

            Map<String, Integer> unigramCounts = new HashMap<>();
            for (String word : words) {
                if (!word.isEmpty()) {
                    unigramCounts.put(word, unigramCounts.getOrDefault(word, 0) + 1);
                }
            }//Emit the map output
            for (Map.Entry<String, Integer> entry : unigramCounts.entrySet()) {
                // The key is the term; value is a posting of docID:count
                emitKey.set(entry.getKey());
                emitValue.set(docID + ":" + entry.getValue());
                context.write(emitKey, emitValue);//set unigram as key in mapper
            }
        }
    }

    public static class UnigramReducer extends Reducer<Text, Text, Text, Text> {//Input Key:Sey sent from mapper unigram,InputVal:docID:count,Output Key:unigram,output Val:docid:totalCount
        private Text reducerRes = new Text();//Final answer

        @Override
        public void reduce(Text key, Iterable<Text> values, Context context)
                throws IOException, InterruptedException {//Called once for each unique key produced by mappers
            Map<String, Integer> docCountMap = new HashMap<>();//Map docID to total counts
            for (Text val : values) {//Each value posting for current unigram
                String[] parts = val.toString().split(":");//Get docID and count
                if (parts.length != 2)
                    continue;
                String docID = parts[0];
                int count = Integer.parseInt(parts[1]);
                docCountMap.put(docID, docCountMap.getOrDefault(docID, 0) + count);
            }//If docID exists add else set to count
                    //docCountMap looks like { "doc1" → 5, "doc2" → 1 }
            List<String> postings = new ArrayList<>();
            for (Map.Entry<String, Integer> entry : docCountMap.entrySet()) {
                postings.add(entry.getKey() + ":" + entry.getValue());
            }//postings is doc1->10,doc2->20 per unigram
            Collections.sort(postings);
            reducerRes.set(String.join(" ", postings));
            context.write(key, reducerRes);
        }
    }

    public static void main(String[] args) throws Exception {
        //If no input and output paths exit
        if (args.length < 2) {
            System.err.println("Invalid number of arguments");
            System.exit(-1);
        }
        Configuration config = new Configuration();
        Job uniJob = Job.getInstance(config, "Unigram Inverted Indexing");//new hadoop job
        uniJob.setJarByClass(UnigramIndexing.class);
        uniJob.setMapperClass(UnigramMapper.class);
        uniJob.setReducerClass(UnigramReducer.class);
        uniJob.setOutputKeyClass(Text.class);
        uniJob.setOutputValueClass(Text.class);

        FileInputFormat.addInputPath(uniJob, new Path(args[0]));//Loook here for input
        FileOutputFormat.setOutputPath(uniJob, new Path(args[1]));//Go here to output

        System.exit(uniJob.waitForCompletion(true) ? 0 : 1);//Code 0 if success else fail
    }
}
