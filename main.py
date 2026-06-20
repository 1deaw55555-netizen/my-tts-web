import customtkinter as ctk
import asyncio
import edge_tts
import threading
import windnd
import os
import time
import psutil
import re
from tkinter import filedialog, Menu, messagebox
from pydub import AudioSegment

# ===== THEME: CYBERPUNK DARK STUDIO =====
# สีหลัก: ดำลึก + neon ส้ม/ทอง + เส้น accent น้ำเงินเย็น

COLORS = {
    "bg_deep":      "#0a0a0f",
    "bg_panel":     "#10101a",
    "bg_card":      "#16162a",
    "bg_input":     "#1a1a2e",
    "accent_gold":  "#f0a500",
    "accent_blue":  "#00d4ff",
    "accent_green": "#00ff9d",
    "accent_red":   "#ff4757",
    "text_main":    "#e8e8f0",
    "text_dim":     "#6b6b8a",
    "text_bright":  "#ffffff",
    "border":       "#2a2a45",
    "btn_primary":  "#f0a500",
    "btn_merge":    "#7c3aed",
    "btn_clear":    "#ff4757",
    "btn_paste":    "#0ea5e9",
    "btn_folder":   "#1e293b",
}

ctk.set_appearance_mode("Dark")
ctk.set_default_color_theme("blue")


class GlowLabel(ctk.CTkLabel):
    """Label ธรรมดา แต่ใช้สีจาก palette"""
    pass


class TTSAppPro(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("AI NOVEL VOICE  ◈  STUDIO EDITION  V5.1")
        self.geometry("1040x1000")
        self.resizable(True, True)
        self.configure(fg_color=COLORS["bg_deep"])

        self._build_header()
        self._build_settings()
        self._build_path_selector()
        self._build_textbox()
        self._build_monitor()
        self._build_buttons()
        self._build_statusbar()

        try:
            windnd.hook_dropfiles(self, self.handle_drop)
        except Exception as e:
            print(f"windnd: {e}")

        self.start_time = 0
        self.update_cpu_usage()

    # ===================== BUILD UI =====================

    def _build_header(self):
        header_frame = ctk.CTkFrame(self, fg_color=COLORS["bg_panel"],
                                    corner_radius=0, border_width=0)
        header_frame.pack(fill="x", pady=(0, 2))

        # แถบ accent ด้านบน
        top_bar = ctk.CTkFrame(header_frame, fg_color=COLORS["accent_gold"],
                                height=3, corner_radius=0)
        top_bar.pack(fill="x")

        inner = ctk.CTkFrame(header_frame, fg_color="transparent")
        inner.pack(pady=(18, 14), padx=40, fill="x")

        # ชื่อโปรแกรม
        ctk.CTkLabel(
            inner,
            text="◈  AI NOVEL VOICE",
            font=("Consolas", 32, "bold"),
            text_color=COLORS["accent_gold"]
        ).pack(side="left")

        ctk.CTkLabel(
            inner,
            text="STUDIO EDITION",
            font=("Consolas", 16),
            text_color=COLORS["accent_blue"]
        ).pack(side="left", padx=(12, 0), pady=(8, 0))

        ctk.CTkLabel(
            inner,
            text="V 5.1",
            font=("Consolas", 12),
            text_color=COLORS["text_dim"]
        ).pack(side="right", pady=(8, 0))

        # เส้นล่าง
        ctk.CTkFrame(header_frame, fg_color=COLORS["border"],
                     height=1, corner_radius=0).pack(fill="x")

    def _build_settings(self):
        outer = ctk.CTkFrame(self, fg_color=COLORS["bg_panel"],
                             corner_radius=12, border_width=1,
                             border_color=COLORS["border"])
        outer.pack(pady=(12, 6), padx=40, fill="x")

        # หัว section
        ctk.CTkLabel(
            outer, text="⚙  CONFIGURATION",
            font=("Consolas", 11, "bold"),
            text_color=COLORS["text_dim"]
        ).pack(anchor="w", padx=20, pady=(12, 2))

        ctk.CTkFrame(outer, fg_color=COLORS["border"],
                     height=1, corner_radius=0).pack(fill="x", padx=20, pady=(0, 12))

        row1 = ctk.CTkFrame(outer, fg_color="transparent")
        row1.pack(fill="x", padx=20, pady=(0, 10))

        # ชื่อไฟล์
        col1 = ctk.CTkFrame(row1, fg_color="transparent")
        col1.pack(side="left", padx=(0, 20))
        ctk.CTkLabel(col1, text="TITLE", font=("Consolas", 10),
                     text_color=COLORS["text_dim"]).pack(anchor="w", pady=(0, 4))
        self.filename_entry = ctk.CTkEntry(
            col1,
            placeholder_text="ระบุชื่อนิยาย...",
            width=310, height=38,
            fg_color=COLORS["bg_input"],
            border_color=COLORS["border"],
            border_width=1,
            text_color=COLORS["text_main"],
            placeholder_text_color=COLORS["text_dim"],
            font=("TH Sarabun New", 14)
        )
        self.filename_entry.pack()

        # เสียง
        col2 = ctk.CTkFrame(row1, fg_color="transparent")
        col2.pack(side="left", padx=(0, 20))
        ctk.CTkLabel(col2, text="VOICE", font=("Consolas", 10),
                     text_color=COLORS["text_dim"]).pack(anchor="w", pady=(0, 4))
        self.voice_option = ctk.CTkOptionMenu(
            col2,
            values=["คุณเปรมวดี (หญิง)", "คุณนิวัฒน์ (ชาย)"],
            width=220, height=38,
            fg_color=COLORS["bg_input"],
            button_color=COLORS["accent_gold"],
            button_hover_color="#c88a00",
            dropdown_fg_color=COLORS["bg_card"],
            dropdown_text_color=COLORS["text_main"],
            text_color=COLORS["text_main"],
            font=("TH Sarabun New", 14)
        )
        self.voice_option.pack()

        # speed
        col3 = ctk.CTkFrame(row1, fg_color="transparent")
        col3.pack(side="left", fill="x", expand=True)
        self.speed_label = ctk.CTkLabel(
            col3, text="SPEED  +0%",
            font=("Consolas", 10), text_color=COLORS["accent_gold"]
        )
        self.speed_label.pack(anchor="w", pady=(0, 4))
        self.speed_slider = ctk.CTkSlider(
            col3, from_=-50, to=50,
            command=self.update_speed_label,
            progress_color=COLORS["accent_gold"],
            button_color=COLORS["accent_gold"],
            button_hover_color="#c88a00",
            fg_color=COLORS["border"],
            height=18
        )
        self.speed_slider.set(0)
        self.speed_slider.pack(fill="x", pady=(0, 4))

        outer.pack_configure(pady=(12, 6))

    def _build_path_selector(self):
        outer = ctk.CTkFrame(self, fg_color=COLORS["bg_panel"],
                             corner_radius=12, border_width=1,
                             border_color=COLORS["border"])
        outer.pack(pady=6, padx=40, fill="x")

        ctk.CTkLabel(
            outer, text="📁  OUTPUT DIRECTORY",
            font=("Consolas", 11, "bold"),
            text_color=COLORS["text_dim"]
        ).pack(anchor="w", padx=20, pady=(12, 2))

        ctk.CTkFrame(outer, fg_color=COLORS["border"],
                     height=1, corner_radius=0).pack(fill="x", padx=20, pady=(0, 10))

        row = ctk.CTkFrame(outer, fg_color="transparent")
        row.pack(fill="x", padx=20, pady=(0, 14))

        self.export_path = ctk.StringVar(value=os.path.expanduser("~\\Documents"))

        self.path_entry = ctk.CTkEntry(
            row,
            textvariable=self.export_path,
            height=38,
            fg_color=COLORS["bg_input"],
            border_color=COLORS["border"],
            border_width=1,
            text_color=COLORS["accent_blue"],
            font=("Consolas", 12)
        )
        self.path_entry.pack(side="left", fill="x", expand=True, padx=(0, 12))

        self.path_btn = ctk.CTkButton(
            row,
            text="⬡  BROWSE",
            command=self.browse_folder,
            width=130, height=38,
            fg_color=COLORS["btn_folder"],
            hover_color="#2d3f55",
            border_width=1,
            border_color=COLORS["accent_blue"],
            text_color=COLORS["accent_blue"],
            font=("Consolas", 13, "bold"),
            corner_radius=8
        )
        self.path_btn.pack(side="left")

    def _build_textbox(self):
        outer = ctk.CTkFrame(self, fg_color=COLORS["bg_panel"],
                             corner_radius=12, border_width=1,
                             border_color=COLORS["border"])
        outer.pack(pady=6, padx=40, fill="both", expand=True)

        # header row
        hrow = ctk.CTkFrame(outer, fg_color="transparent")
        hrow.pack(fill="x", padx=20, pady=(12, 2))

        ctk.CTkLabel(
            hrow, text="◎  TEXT INPUT",
            font=("Consolas", 11, "bold"),
            text_color=COLORS["text_dim"]
        ).pack(side="left")

        self.char_count_label = ctk.CTkLabel(
            hrow, text="0 / 500,000",
            font=("Consolas", 11),
            text_color=COLORS["text_dim"]
        )
        self.char_count_label.pack(side="right")

        ctk.CTkFrame(outer, fg_color=COLORS["border"],
                     height=1, corner_radius=0).pack(fill="x", padx=20, pady=(0, 10))

        self.textbox = ctk.CTkTextbox(
            outer,
            font=("TH Sarabun New", 16),
            fg_color=COLORS["bg_input"],
            border_color=COLORS["border"],
            border_width=1,
            text_color=COLORS["text_main"],
            scrollbar_button_color=COLORS["border"],
            scrollbar_button_hover_color=COLORS["accent_gold"],
            wrap="word",
            corner_radius=8
        )
        self.textbox.pack(padx=20, fill="both", expand=True)

        # toolbar
        toolbar = ctk.CTkFrame(outer, fg_color="transparent")
        toolbar.pack(fill="x", padx=20, pady=(8, 14))

        self.paste_btn = ctk.CTkButton(
            toolbar, text="⬇  PASTE",
            command=self.paste_text,
            width=110, height=30,
            fg_color=COLORS["btn_paste"],
            hover_color="#0284c7",
            font=("Consolas", 12, "bold"),
            corner_radius=6
        )
        self.paste_btn.pack(side="left", padx=(0, 8))

        self.clear_btn = ctk.CTkButton(
            toolbar, text="✕  CLEAR",
            command=self.clear_all,
            width=100, height=30,
            fg_color="transparent",
            hover_color=COLORS["bg_card"],
            border_width=1,
            border_color=COLORS["accent_red"],
            text_color=COLORS["accent_red"],
            font=("Consolas", 12, "bold"),
            corner_radius=6
        )
        self.clear_btn.pack(side="left")

        ctk.CTkLabel(
            toolbar,
            text="↳ drag & drop .txt supported",
            font=("Consolas", 10),
            text_color=COLORS["text_dim"]
        ).pack(side="right")

        # context menu
        self.context_menu = Menu(self, tearoff=0,
                                 bg=COLORS["bg_card"], fg=COLORS["text_main"],
                                 activebackground=COLORS["accent_gold"],
                                 activeforeground=COLORS["bg_deep"],
                                 borderwidth=0)
        self.context_menu.add_command(label="⬇  วาง (Paste)", command=self.paste_text)
        self.context_menu.add_command(label="⬆  คัดลอก (Copy)", command=self.copy_text)
        self.context_menu.add_separator()
        self.context_menu.add_command(label="✕  ล้างทั้งหมด", command=self.clear_all)

        self.textbox.bind("<Button-3>", lambda e: self.context_menu.tk_popup(e.x_root, e.y_root))
        self.textbox.bind("<KeyRelease>", self.update_char_count)
        self.textbox.bind("<Control-v>", lambda e: self._do_paste())
        self.textbox.bind("<Control-V>", lambda e: self._do_paste())
        self.textbox.bind("<Control-c>", lambda e: self.copy_text())
        self.textbox.bind("<Control-C>", lambda e: self.copy_text())

    def _build_monitor(self):
        outer = ctk.CTkFrame(self, fg_color=COLORS["bg_panel"],
                             corner_radius=12, border_width=1,
                             border_color=COLORS["border"])
        outer.pack(pady=6, padx=40, fill="x")

        row = ctk.CTkFrame(outer, fg_color="transparent")
        row.pack(fill="x", padx=20, pady=12)

        # CPU
        cpu_box = ctk.CTkFrame(row, fg_color=COLORS["bg_card"],
                               corner_radius=8, border_width=1,
                               border_color=COLORS["border"])
        cpu_box.pack(side="left", padx=(0, 10), ipadx=16, ipady=6)
        ctk.CTkLabel(cpu_box, text="CPU", font=("Consolas", 9),
                     text_color=COLORS["text_dim"]).pack()
        self.cpu_label = ctk.CTkLabel(cpu_box, text="0%",
                                      font=("Consolas", 16, "bold"),
                                      text_color=COLORS["accent_blue"])
        self.cpu_label.pack()

        # ETA
        eta_box = ctk.CTkFrame(row, fg_color=COLORS["bg_card"],
                               corner_radius=8, border_width=1,
                               border_color=COLORS["border"])
        eta_box.pack(side="left", padx=(0, 10), ipadx=16, ipady=6)
        ctk.CTkLabel(eta_box, text="ETA", font=("Consolas", 9),
                     text_color=COLORS["text_dim"]).pack()
        self.eta_label = ctk.CTkLabel(eta_box, text="--:--",
                                      font=("Consolas", 16, "bold"),
                                      text_color=COLORS["accent_gold"])
        self.eta_label.pack()

        # PARTS
        parts_box = ctk.CTkFrame(row, fg_color=COLORS["bg_card"],
                                 corner_radius=8, border_width=1,
                                 border_color=COLORS["border"])
        parts_box.pack(side="left", ipadx=16, ipady=6)
        ctk.CTkLabel(parts_box, text="PARTS", font=("Consolas", 9),
                     text_color=COLORS["text_dim"]).pack()
        self.parts_label = ctk.CTkLabel(parts_box, text="0 / 0",
                                        font=("Consolas", 16, "bold"),
                                        text_color=COLORS["accent_green"])
        self.parts_label.pack()

        # Progress bar
        self.progress_bar = ctk.CTkProgressBar(
            outer, height=10,
            progress_color=COLORS["accent_gold"],
            fg_color=COLORS["bg_input"],
            corner_radius=5
        )
        self.progress_bar.set(0)
        self.progress_bar.pack(fill="x", padx=20, pady=(0, 14))

    def _build_buttons(self):
        row = ctk.CTkFrame(self, fg_color="transparent")
        row.pack(pady=(6, 4))

        self.start_btn = ctk.CTkButton(
            row,
            text="▶  RENDER  ULTRA 500K",
            command=self.run_turbo,
            width=340, height=58,
            fg_color=COLORS["accent_gold"],
            hover_color="#c88a00",
            text_color=COLORS["bg_deep"],
            font=("Consolas", 18, "bold"),
            corner_radius=10,
            border_width=0
        )
        self.start_btn.pack(side="left", padx=12)

        self.merge_btn = ctk.CTkButton(
            row,
            text="⬡  MERGE  MP3",
            command=self.merge_audio,
            width=240, height=58,
            fg_color=COLORS["btn_merge"],
            hover_color="#6d28d9",
            text_color=COLORS["text_bright"],
            font=("Consolas", 16, "bold"),
            corner_radius=10,
            border_width=0
        )
        self.merge_btn.pack(side="left", padx=12)

    def _build_statusbar(self):
        bar = ctk.CTkFrame(self, fg_color=COLORS["bg_panel"],
                           corner_radius=0, height=36)
        bar.pack(fill="x", side="bottom")
        ctk.CTkFrame(bar, fg_color=COLORS["border"],
                     height=1, corner_radius=0).pack(fill="x")
        self.status_label = ctk.CTkLabel(
            bar,
            text="◈  READY  —  MAX 500,000 CHARACTERS",
            font=("Consolas", 11),
            text_color=COLORS["text_dim"]
        )
        self.status_label.pack(side="left", padx=20, pady=8)

    # ===================== HELPERS =====================

    def _do_paste(self):
        try:
            text = self.clipboard_get()
            if text:
                self.textbox.insert("insert", text)
                self.update_char_count()
        except Exception as e:
            print(f"Paste error: {e}")
        return "break"

    def paste_text(self):
        self._do_paste()

    def copy_text(self):
        try:
            sel = self.textbox.get("sel.first", "sel.last")
            self.clipboard_clear()
            self.clipboard_append(sel)
        except:
            pass

    def clear_all(self):
        self.textbox.delete("1.0", "end")
        self.update_char_count()

    def update_char_count(self, event=None):
        count = len(self.textbox.get("1.0", "end-1c"))
        if count > 500000:
            self.char_count_label.configure(
                text=f"{count:,} / 500,000  ⚠",
                text_color=COLORS["accent_red"]
            )
        else:
            pct = count / 500000
            color = COLORS["accent_green"] if pct < 0.7 else COLORS["accent_gold"] if pct < 0.9 else COLORS["accent_red"]
            self.char_count_label.configure(
                text=f"{count:,} / 500,000",
                text_color=color
            )

    def update_cpu_usage(self):
        try:
            self.cpu_label.configure(text=f"{psutil.cpu_percent()}%")
        except:
            pass
        self.after(1000, self.update_cpu_usage)

    def update_speed_label(self, value):
        self.speed_label.configure(text=f"SPEED  {int(value):+d}%")

    def browse_folder(self):
        sel = filedialog.askdirectory(
            title="Select Output Directory",
            initialdir=self.export_path.get()
        )
        if sel:
            self.export_path.set(sel)
            self.status_label.configure(
                text=f"◈  OUTPUT  →  {sel}",
                text_color=COLORS["accent_blue"]
            )

    def handle_drop(self, files):
        try:
            path = files[0].decode('cp874')
            if path.endswith('.txt'):
                with open(path, "r", encoding="utf-8") as f:
                    content = f.read()
                self.textbox.delete("1.0", "end")
                self.textbox.insert("1.0", content)
                self.update_char_count()
                self.filename_entry.delete(0, "end")
                self.filename_entry.insert(0, os.path.basename(path).replace(".txt", ""))
                self.status_label.configure(
                    text=f"◈  LOADED  →  {os.path.basename(path)}",
                    text_color=COLORS["accent_green"]
                )
        except Exception as e:
            messagebox.showerror("Error", f"Cannot load file: {e}")

    def smart_split(self, text, limit=20000):
        chunks = []
        while len(text) > limit:
            idx = text.rfind('\n', 0, limit)
            if idx == -1:
                idx = text.rfind(' ', 0, limit)
            if idx == -1:
                idx = limit
            chunks.append(text[:idx].strip())
            text = text[idx:].strip()
        if text:
            chunks.append(text)
        return chunks

    # ===================== CORE TTS =====================

    def run_turbo(self):
        text = self.textbox.get("1.0", "end-1c").strip()
        if not text:
            messagebox.showwarning("Warning", "กรุณาใส่ข้อความก่อนครับ!")
            return
        dest = self.export_path.get()
        if not os.path.exists(dest):
            messagebox.showerror("Error", f"ไม่พบโฟลเดอร์: {dest}\nกรุณาเลือกโฟลเดอร์ก่อนครับ!")
            return
        count = len(text)
        if count > 500000:
            if not messagebox.askyesno("Confirm", f"ข้อความมี {count:,} อักขระ\nต้องการดำเนินการต่อไหม?"):
                return
        self.start_time = time.time()
        threading.Thread(target=lambda: asyncio.run(self.convert_all()), daemon=True).start()

    async def convert_all(self):
        text = self.textbox.get("1.0", "end-1c").strip()
        title = self.filename_entry.get().strip() or "Novel_Master"
        dest = self.export_path.get()

        self.after(0, lambda: self.start_btn.configure(state="disabled"))
        self.after(0, lambda: self.merge_btn.configure(state="disabled"))
        self.after(0, lambda: self.progress_bar.set(0))

        voice = "th-TH-PremwadeeNeural" if "หญิง" in self.voice_option.get() else "th-TH-NiwatNeural"
        rate = f"{int(self.speed_slider.get()):+d}%"

        chunks = self.smart_split(text)
        total = len(chunks)
        self.after(0, lambda: self.parts_label.configure(text=f"0 / {total}"))

        semaphore = asyncio.Semaphore(8)
        failed_parts = []
        completed = 0
        lock = asyncio.Lock()

        async def worker(chunk, i):
            nonlocal completed
            out = os.path.join(dest, f"{title}_p{i+1}.mp3")

            if os.path.exists(out) and os.path.getsize(out) > 1000:
                async with lock:
                    completed += 1
                self.after(0, lambda c=completed: self.progress_bar.set(c / total))
                self.after(0, lambda c=completed: self.parts_label.configure(text=f"{c} / {total}"))
                return

            async with semaphore:
                for att in range(5):
                    try:
                        label = f"RENDERING  {i+1}/{total}" + (f"  [retry {att}]" if att > 0 else "")
                        self.after(0, lambda l=label: self.status_label.configure(
                            text=f"◈  {l}", text_color=COLORS["accent_gold"]
                        ))
                        await edge_tts.Communicate(chunk, voice, rate=rate).save(out)
                        if os.path.exists(out) and os.path.getsize(out) > 1000:
                            async with lock:
                                completed += 1
                                elapsed = time.time() - self.start_time
                                avg = elapsed / completed
                                rem = avg * (total - completed)
                            self.after(0, lambda r=rem: self.eta_label.configure(
                                text=f"{int(r//60)}m {int(r%60)}s"
                            ))
                            self.after(0, lambda c=completed: self.progress_bar.set(c / total))
                            self.after(0, lambda c=completed: self.parts_label.configure(
                                text=f"{c} / {total}"
                            ))
                            return
                    except Exception as e:
                        print(f"Part {i+1} att {att+1}: {e}")
                        await asyncio.sleep(2 ** att)

                failed_parts.append(i + 1)

        await asyncio.gather(*[worker(chunk, i) for i, chunk in enumerate(chunks)])

        self.after(0, lambda: self.start_btn.configure(state="normal"))
        self.after(0, lambda: self.merge_btn.configure(state="normal"))
        self.after(0, lambda: self.eta_label.configure(text="DONE ✓"))

        if failed_parts:
            self.after(0, lambda: self.status_label.configure(
                text=f"◈  WARNING  —  FAILED PARTS: {failed_parts}",
                text_color=COLORS["accent_red"]
            ))
            self.after(0, lambda: messagebox.showwarning(
                "Incomplete",
                f"พาร์ทที่ล้มเหลว: {failed_parts}\n\nกด RENDER อีกครั้ง ระบบจะข้ามพาร์ทที่สำเร็จแล้ว"
            ))
        else:
            self.after(0, lambda: self.status_label.configure(
                text=f"◈  COMPLETE  —  {total} PARTS  |  กด MERGE ได้เลย",
                text_color=COLORS["accent_green"]
            ))
            os.startfile(dest)

    # ===================== MERGE =====================

    def merge_audio(self):
        title = self.filename_entry.get().strip() or "Novel_Master"
        dest = self.export_path.get()
        if not os.path.exists(dest):
            messagebox.showerror("Error", "ไม่พบโฟลเดอร์ที่เลือก")
            return
        try:
            files_to_merge = sorted(
                [f for f in os.listdir(dest)
                 if f.startswith(title) and re.search(r'_p\d+\.mp3$', f)],
                key=lambda f: int(re.search(r'_p(\d+)\.mp3$', f).group(1))
            )
            if not files_to_merge:
                messagebox.showwarning("Warning", f"ไม่พบไฟล์ {title}_p1.mp3, {title}_p2.mp3 ...")
                return

            self.merge_btn.configure(state="disabled")
            self.progress_bar.set(0)
            self.status_label.configure(
                text=f"◈  MERGING  {len(files_to_merge)}  PARTS...",
                text_color=COLORS["btn_merge"]
            )
            self.update()

            combined = AudioSegment.empty()
            for i, file in enumerate(files_to_merge):
                combined += AudioSegment.from_mp3(os.path.join(dest, file))
                self.progress_bar.set((i + 1) / len(files_to_merge))
                self.status_label.configure(
                    text=f"◈  MERGING  {i+1} / {len(files_to_merge)}"
                )
                self.update()

            out_path = os.path.join(dest, f"{title}_Full_Master.mp3")
            combined.export(out_path, format="mp3")
            self.merge_btn.configure(state="normal")
            self.progress_bar.set(1)
            self.status_label.configure(
                text=f"◈  MERGED  —  {title}_Full_Master.mp3",
                text_color=COLORS["accent_green"]
            )
            messagebox.showinfo("Complete", f"รวม {len(files_to_merge)} พาร์ทสำเร็จ!\n\n{title}_Full_Master.mp3")
            os.startfile(dest)
        except Exception as e:
            self.merge_btn.configure(state="normal")
            messagebox.showerror("Error", str(e))


if __name__ == "__main__":
    TTSAppPro().mainloop()
