import sys, json, mlx_whisper
r = mlx_whisper.transcribe(sys.argv[1], path_or_hf_repo="mlx-community/whisper-large-v3-turbo", language=sys.argv[3], word_timestamps=True, initial_prompt=None)
words = [{"w": w["word"].strip(), "s": round(w["start"],2), "e": round(w["end"],2)} for seg in r["segments"] for w in seg["words"]]
json.dump(words, open(sys.argv[2], "w"), ensure_ascii=False, indent=0)
print(r["text"]); print(len(words))
for w in words: print(w)
