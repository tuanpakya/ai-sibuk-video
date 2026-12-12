import sys
from faster_whisper import WhisperModel
m = WhisperModel("small", device="cpu", compute_type="int8")
for f in sys.argv[1:]:
    segs, _ = m.transcribe(f, language="ms", word_timestamps=True)
    print("==", f)
    for s in segs:
        print(f"{s.start:5.2f}-{s.end:5.2f} {s.text}")
