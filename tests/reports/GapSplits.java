// The generator of tests/reports/splits_oracle.py (LODESTAR 2.5, the split-bars work, stage S0).
//
// WHAT IT PRINTS, for each MS Project file named on the command line, read by the vendored MPXJ
// (tools/mpxj/lib/mpxj-16.2.0.jar) from the .mpp ITSELF — never from a converted XML:
//
//   F <path> <sha256 of the file's bytes> <non-summary tasks> <MPXJ-split tasks> <MPXJ_W-split tasks>
//     <split milestones> <segment ends off the whole minute>
//   S <Unique ID> <start>/<end>;<start>/<end>...     one line per task MPXJ_W calls split
//   W <Unique ID> <reversed|outside>[,outside]       one line per task the rule must WITHHOLD
//
// MPXJ_W: Task.getWorkSplits() (MPXJ's own ranges of worked time), then every gap between two
// consecutive ranges MERGED when MPXJ's own calendar for the task (Task.getEffectiveCalendar())
// finds NO day ALL of whose working time lies inside the gap's instants — asked day by day from
// the date the open range ends to the date the next one starts, both included, at the minute
// (ProjectCalendar.getWork(LocalDate) against getWork(LocalDateTime, LocalDateTime) over the part
// of that day the gap covers) — and merged when the next range starts at or before the open
// one's end (an overlap). A task left with fewer than two ranges is not split. This is the
// stoppage rule in lead ruling R-83 L1's words, as R-99 reads them ("a hole is a gap when ALL the
// working time of some day of the task's own calendar lies inside the hole's instants"; until
// R-99 this program counted only the dates strictly between, and so missed a whole working day
// at a gap's ends), computed from MPXJ's reading of the .mpp and MPXJ's calendar, with nothing
// of LODESTAR's reader in it.
//
// WITHHOLD (DESIGN-v2 §3 refusal R-a): a non-summary task one of whose bookings (every
// ResourceAssignment, the unassigned one included) holds a raw time-phased block of actual or
// remaining regular work whose finish is before its start ("reversed"), or a block with work in it
// that starts before the task's Start or ends after its Finish by more than one minute
// ("outside"). Refusal R-c (a block whose text does not parse) has no form in a binary .mpp: it is
// held by the synthetic schedules of test_schedule_splits.py only.
//
// Every method used was looked up with javap on mpxj-16.2.0.jar (2026-12-10): UniversalProjectReader
// .read(String); ProjectFile.getTasks(); Task.getUniqueID/getSummary/getMilestone/getStart/
// getFinish/getWorkSplits/getEffectiveCalendar/getResourceAssignments; LocalDateTimeRange.getStart/
// getEnd; ProjectCalendar.getWork(LocalDate, TimeUnit) and getWork(LocalDateTime, LocalDateTime,
// TimeUnit) (looked up 2026-12-10 for R-99); ResourceAssignment.getRawTimephasedActual
// RegularWork/getRawTimephasedRemainingRegularWork; TimephasedItem.getStart/getFinish/
// getTotalAmount; Duration.getDuration.
//
// RUN (from the repository root; nothing is written anywhere — the source-file launcher compiles in
// memory, and MPXJ's own scratch copy goes to the folder -Djava.io.tmpdir names):
//   java -Djava.io.tmpdir=<an empty temporary folder> -cp "tools/mpxj/lib/*" \
//        tests/reports/GapSplits.java <file.mpp> ...
import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Paths;
import java.security.MessageDigest;
import java.security.NoSuchAlgorithmException;
import java.time.LocalDate;
import java.time.LocalDateTime;
import java.time.format.DateTimeFormatter;
import java.util.ArrayList;
import java.util.List;
import java.util.TreeMap;
import java.util.TreeSet;
import org.mpxj.Duration;
import org.mpxj.LocalDateTimeRange;
import org.mpxj.ProjectCalendar;
import org.mpxj.ProjectFile;
import org.mpxj.ResourceAssignment;
import org.mpxj.Task;
import org.mpxj.TimeUnit;
import org.mpxj.TimephasedWork;
import org.mpxj.reader.UniversalProjectReader;

public class GapSplits {
    private static final DateTimeFormatter MINUTE = DateTimeFormatter.ofPattern("yyyy-MM-dd'T'HH:mm");
    // MPXJ sums a day's working time in floating point: a millionth of a minute is equality
    private static final double MINUTE_TOLERANCE = 1e-6;

    public static void main(String[] args) throws Exception {
        for (String path : args) {
            dump(path);
        }
    }

    private static String sha256(String path) throws IOException, NoSuchAlgorithmException {
        byte[] digest = MessageDigest.getInstance("SHA-256").digest(Files.readAllBytes(Paths.get(path)));
        StringBuilder hex = new StringBuilder();
        for (byte b : digest) {
            hex.append(String.format("%02x", b));
        }
        return hex.toString();
    }

    private static void dump(String path) throws Exception {
        ProjectFile project = new UniversalProjectReader().read(path);
        TreeMap<Integer, String> split = new TreeMap<>();
        TreeMap<Integer, String> withheld = new TreeMap<>();
        int leaves = 0, raw = 0, milestones = 0, offMinute = 0;
        for (Task task : project.getTasks()) {
            if (task.getUniqueID() == null || task.getSummary()) {
                continue;
            }
            leaves++;
            String why = withhold(task);
            if (!why.isEmpty()) {
                withheld.put(task.getUniqueID(), why);
            }
            List<LocalDateTimeRange> ranges = task.getWorkSplits();
            if (ranges == null || ranges.size() < 2) {
                continue;
            }
            raw++;
            List<LocalDateTime[]> merged = mergeWithoutWorkingDay(ranges, task.getEffectiveCalendar());
            if (merged.size() < 2) {
                continue;
            }
            if (task.getMilestone()) {
                milestones++;
            }
            StringBuilder line = new StringBuilder();
            for (LocalDateTime[] segment : merged) {
                if (segment[0].getSecond() != 0 || segment[0].getNano() != 0) offMinute++;
                if (segment[1].getSecond() != 0 || segment[1].getNano() != 0) offMinute++;
                if (line.length() > 0) line.append(';');
                line.append(MINUTE.format(segment[0])).append('/').append(MINUTE.format(segment[1]));
            }
            split.put(task.getUniqueID(), line.toString());
        }
        System.out.println("F\t" + path + "\t" + sha256(path) + "\t" + leaves + "\t" + raw + "\t" + split.size()
            + "\t" + milestones + "\t" + offMinute);
        for (Integer uid : split.keySet()) {
            System.out.println("S\t" + uid + "\t" + split.get(uid));
        }
        for (Integer uid : withheld.keySet()) {
            System.out.println("W\t" + uid + "\t" + withheld.get(uid));
        }
    }

    // MPXJ's ranges, in MPXJ's order, merged across every gap holding no whole working day of the
    // task's own calendar (as MPXJ reads it), and across every overlap.
    private static List<LocalDateTime[]> mergeWithoutWorkingDay(List<LocalDateTimeRange> ranges, ProjectCalendar calendar) {
        List<LocalDateTime[]> out = new ArrayList<>();
        for (LocalDateTimeRange range : ranges) {
            LocalDateTime start = range.getStart(), end = range.getEnd();
            if (!out.isEmpty()) {
                LocalDateTime[] open = out.get(out.size() - 1);
                if (!start.isAfter(open[1]) || !wholeWorkingDayInside(calendar, open[1], start)) {
                    if (end.isAfter(open[1])) open[1] = end;
                    continue;
                }
            }
            out.add(new LocalDateTime[] {start, end});
        }
        return out;
    }

    // R-83 L1's words (lead ruling R-99): the hole from `end` to `start` is a STOP when ALL the
    // working time of some day of the task's calendar lies inside its instants. Asked of MPXJ's
    // calendar day by day, from the date the hole opens to the date it closes, both included:
    // the day's working minutes (getWork(LocalDate)) against the working minutes MPXJ counts
    // between the later of `end` and the day's midnight and the earlier of `start` and the next
    // midnight (getWork(LocalDateTime, LocalDateTime)). Equal and more than none: the whole
    // working day is inside the hole.
    private static boolean wholeWorkingDayInside(ProjectCalendar calendar, LocalDateTime end, LocalDateTime start) {
        for (LocalDate d = end.toLocalDate(); !d.isAfter(start.toLocalDate()); d = d.plusDays(1)) {
            double day = calendar.getWork(d, TimeUnit.MINUTES).getDuration();
            if (day <= 0) continue;
            LocalDateTime from = d.atStartOfDay(), to = d.plusDays(1).atStartOfDay();
            if (end.isAfter(from)) from = end;
            if (start.isBefore(to)) to = start;
            if (!to.isAfter(from)) continue;
            double inside = calendar.getWork(from, to, TimeUnit.MINUTES).getDuration();
            if (Math.abs(inside - day) < MINUTE_TOLERANCE) return true;
        }
        return false;
    }

    private static String withhold(Task task) {
        TreeSet<String> why = new TreeSet<>();
        LocalDateTime first = task.getStart(), last = task.getFinish();
        for (ResourceAssignment booking : task.getResourceAssignments()) {
            List<TimephasedWork> blocks = new ArrayList<>();
            if (booking.getRawTimephasedActualRegularWork() != null) blocks.addAll(booking.getRawTimephasedActualRegularWork());
            if (booking.getRawTimephasedRemainingRegularWork() != null) blocks.addAll(booking.getRawTimephasedRemainingRegularWork());
            for (TimephasedWork block : blocks) {
                LocalDateTime s = block.getStart(), f = block.getFinish();
                if (s == null || f == null) continue;
                if (f.isBefore(s)) why.add("reversed");
                Duration amount = block.getTotalAmount();
                boolean worked = amount != null && amount.getDuration() > 0;
                if (worked && first != null && last != null
                    && (s.isBefore(first.minusMinutes(1)) || f.isAfter(last.plusMinutes(1)))) {
                    why.add("outside");
                }
            }
        }
        return String.join(",", why);
    }
}
