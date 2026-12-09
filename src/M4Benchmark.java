import java.nio.file.*;
import java.io.*;
import java.util.*;

import gr.imsi.athenarc.visual.middleware.datasource.*;
import gr.imsi.athenarc.visual.middleware.datasource.config.*;
import gr.imsi.athenarc.visual.middleware.domain.*;
import gr.imsi.athenarc.visual.middleware.experiments.Experiments;

public class M4Benchmark {

    public static void main(String[] args) throws Exception {

        Properties config = Experiments.readProperties();

        DataSource source = DataSourceFactory.createDataSource(
            new PostgreSQLConfiguration.Builder()
                .url(config.getProperty("postgres.url"))
                .username(config.getProperty("postgres.username"))
                .password(config.getProperty("postgres.password"))
                .schema("public")
                .table("manufacturing_exp")
                .timeFormat("yyyy-MM-dd[ HH:mm:ss.SSS]")
                .build()
        );

        List<String> lines = Files.readAllLines(Paths.get(args[0]));

        try (PrintWriter writer = new PrintWriter(args[1])) {

            writer.println("query,from,to,width,results,time_sec");

            for (int i = 1; i < lines.size(); i++) {

                String[] row = lines.get(i).split(",", 7);

                int query = Integer.parseInt(row[1]);
                int width = Integer.parseInt(row[2]);
                long from = Long.parseLong(row[4]);
                long to = Long.parseLong(row[5]);

                Map<Integer, List<TimeInterval>> intervals =
                    new HashMap<>();

                intervals.put(0, List.of(new TimeRange(from, to)));

                Map<Integer, Integer> groups = new HashMap<>();
                groups.put(0, width);

                long start = System.nanoTime();

                long count = 0;

                for (AggregatedDataPoint point :
                    source.getM4DataPoints(
                        from, to, intervals, groups)) {

                    if (point == null) {
                        throw new IllegalStateException(
                            "Invalid M4 result");
                    }

                    count++;
                }

                double seconds =
                    (System.nanoTime() - start) / 1e9;

                if (count == 0) {
                    throw new IllegalStateException(
                        "Empty M4 result for query " + query);
                }

                writer.printf(Locale.ROOT,
                    "%d,%d,%d,%d,%d,%.9f%n",
                    query, from, to, width, count, seconds);

                writer.flush();

                System.out.printf(Locale.ROOT,
                    "M4 query %d: %.6f seconds, %d results%n",
                    query, seconds, count);
            }

        } finally {
            source.closeConnection();
        }
    }
}