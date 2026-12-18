import sys, json, mlx_whisper
r = mlx_whisper.transcribe(sys.argv[1], path_or_hf_repo="mlx-community/whisper-large-v3-turbo", word_timestamps=True)
words = [{"w": w["word"].strip(), "s": round(float(w["start"]),2), "e": round(float(w["end"]),2)} for seg in r["segments"] for w in seg["words"]]
json.dump(words, open(sys.argv[2], "w"), ensure_ascii=False)
print(r["language"]); print(" ".join(f'{w["w"]}[{w["s"]}-{w["e"]}]' for w in words))
