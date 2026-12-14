"""Desktop entry point. Review runs locally in the default browser."""
import os
import threading
import tkinter as tk
import webbrowser
from pathlib import Path
from queue import Queue
from tkinter import filedialog, messagebox, ttk
from cueweave import run


def main():
    root = tk.Tk()
    root.title("CueWeave  ·  对稿")
    root.geometry("720x420")
    root.minsize(600, 400)
    root.columnconfigure(1, weight=1)
    ttk.Label(root, text="对稿    /    CueWeave", font=("Segoe UI", 22, "bold")).grid(
        row=0, column=0, columnspan=3, sticky="w", padx=22, pady=19)
    values = [tk.StringVar(value=v) for v in [
        "", "", os.getenv("CUEWEAVE_MODEL", ""),
        os.getenv("CUEWEAVE_OUTPUT", str(Path.home() / "CueWeave-output"))]]
    status = tk.StringVar(value="只在本机处理，视频识别可能需要几分钟。  ·  Runs locally. Allow several minutes.")
    lang = tk.StringVar(value="zh")
    result = Queue()

    def browse(i):
        if i < 2:
            path = filedialog.askopenfilename(filetypes=[
                ("Media / SRT" if i == 0 else "Script", "*.mp4 *.mov *.mkv *.mp3 *.wav *.m4a *.srt" if i == 0 else "*.txt *.md"),
                ("All", "*.*")])
        else:
            path = filedialog.askdirectory()
        if path:
            values[i].set(path)

    for i, label in enumerate(["音视频或字幕 / Media or SRT", "文字稿 / Script", "语音模型 / Model", "结果目录 / Save to"]):
        ttk.Label(root, text=label).grid(row=i+1, column=0, sticky="w", padx=22)
        ttk.Entry(root, textvariable=values[i]).grid(row=i+1, column=1, sticky="ew", ipady=4)
        ttk.Button(root, text="选择 / Browse", command=lambda n=i: browse(n)).grid(
            row=i+1, column=2, padx=18, pady=7)
    ttk.Label(root, text="口播和界面 / Language").grid(row=5, column=0, sticky="w", padx=22)
    frame = ttk.Frame(root)
    frame.grid(row=5, column=1, sticky="w", pady=10)
    for value, text in [("zh", "简体中文    "), ("en", "English")]:
        ttk.Radiobutton(frame, text=text, value=value, variable=lang).pack(side="left")

    def poll():
        if result.empty():
            root.after(300, poll)
            return
        path, error = result.get()
        start.configure(state="normal")
        if error:
            status.set("请检查输入文件和模型。 / Check files and model.")
            messagebox.showerror("CueWeave", error)
        else:
            status.set(str(path))
            webbrowser.open(path.resolve().as_uri())

    def launch():
        media, script, model, dest = [v.get().strip() for v in values]
        if not media or not script or not dest:
            messagebox.showinfo("CueWeave", "请选择素材、文字稿和输出目录。 / Select media, script and output.")
            return
        language = lang.get()
        def job():
            try:
                result.put((run(Path(media), Path(script), Path(dest), model, language), None))
            except Exception as e:
                result.put((None, str(e)))
        start.configure(state="disabled")
        status.set("正在处理，请稍候… / Processing locally…")
        threading.Thread(target=job, daemon=True).start()
        root.after(300, poll)

    start = ttk.Button(root, text="开始对稿   /   Start review", command=launch)
    start.grid(row=6, column=0, columnspan=3, sticky="ew", padx=22, pady=8, ipady=7)
    ttk.Label(root, textvariable=status, wraplength=600).grid(row=7, column=0, columnspan=3, padx=22, sticky="w")
    root.mainloop()


if __name__ == "__main__":
    main()
