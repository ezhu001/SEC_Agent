"""One version per process, persistent encoder, references never enter this process."""
import json
from pathlib import Path
import sys


class Connection:
    def recv(self):
        line = sys.stdin.readline()
        return json.loads(line) if line else None

    def send(self, message):
        print(json.dumps(message, ensure_ascii=False), flush=True)


if __name__ == "__main__":
    import financial_filing_agent
    from evaluation.batch_runner import worker
    config = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    channel = Connection()
    channel.send({"kind": "ready", "source_module": financial_filing_agent.__file__})
    worker(channel, config)
