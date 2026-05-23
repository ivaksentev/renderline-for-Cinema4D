"""Small log helpers."""

import datetime
import os


class BatchLog(object):
    def __init__(self):
        self.lines = []

    def add(self, message):
        self.lines.append(str(message))

    def clear(self):
        self.lines = []

    def as_text(self):
        return "\n".join(self.lines)


def write_batch_log(output_folder, jobs, messages, result):
    if not output_folder:
        return None

    if not os.path.isdir(output_folder):
        os.makedirs(output_folder)

    path = os.path.join(output_folder, "renderline_log.txt")
    lines = []
    lines.append("Renderline")
    lines.append("Timestamp: %s" % datetime.datetime.now().isoformat(timespec="seconds"))
    lines.append("")

    if result is not None:
        lines.append("Summary:")
        lines.append("  completed: %s" % result.get("completed", 0))
        lines.append("  failed: %s" % result.get("failed", 0))
        lines.append("  skipped: %s" % result.get("skipped", 0))
        lines.append("  stopped: %s" % result.get("stopped", False))
        lines.append("  last_result: %s" % result.get("last_result", None))
        lines.append("")

    lines.append("Jobs:")
    for job in jobs:
        lines.append("  %03d [%s] [%s] %s" % (job.index + 1, job.pass_type, job.status, job.output_path))
        lines.append("       label: %s" % job.get_label())
        if job.error:
            lines.append("       error: %s" % job.error)
    lines.append("")

    lines.append("Messages:")
    for message in messages:
        lines.append("  %s" % message)

    with open(path, "w", encoding="utf-8") as handle:
        handle.write("\n".join(lines))
        handle.write("\n")
    return path
