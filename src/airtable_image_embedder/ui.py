from __future__ import annotations

import tkinter as tk
from pathlib import Path
from tkinter import filedialog, messagebox, ttk

from .pipeline import run_embed_pipeline
from .ui_helpers import (
    POSITION_APPEND,
    POSITION_CUSTOM,
    POSITION_MODE_VALUES,
    build_pipeline_options,
    describe_preview_layout,
    find_demo_csv_path,
    load_image_columns,
    parse_preview_position,
    suggest_output_path,
)

BG_PAGE = "#F5F7FB"
BG_CARD = "#FFFFFF"
FG_MAIN = "#1F2937"
FG_SUB = "#667085"
ACCENT = "#F47C2A"
BTN_PRIMARY_BG = "#344054"
BTN_PRIMARY_BG_DISABLED = "#C9D1DB"
ENTRY_BG = "#FCFDFE"
BORDER = "#D9E1EC"


class AirtableImageEmbedderUI:
    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.root.title("AIE - Airtable 图片嵌入工具")
        self.root.geometry("1080x760")
        self.root.minsize(940, 640)
        self.root.configure(bg=BG_PAGE)

        self.input_var = tk.StringVar()
        self.output_var = tk.StringVar()
        self.image_column_var = tk.StringVar()
        self.image_height_var = tk.StringVar(value="100")
        self.max_images_var = tk.StringVar(value="1")
        self.preview_column_var = tk.StringVar(value="图片预览")
        self.preview_position_mode_var = tk.StringVar(value=POSITION_APPEND)
        self.preview_position_custom_var = tk.StringVar(value="")
        self.timeout_var = tk.StringVar(value="15")
        self.status_var = tk.StringVar(value="就绪")
        self.preview_effect_var = tk.StringVar(value="预计效果：会生成 图片预览，加载列名后会显示准确插入位置。")

        self._current_columns: list[str] = []

        self.column_combo: ttk.Combobox
        self.position_mode_combo: ttk.Combobox
        self.position_custom_entry: ttk.Entry
        self.log_text: tk.Text
        self.run_button: ttk.Button
        self.refresh_button: ttk.Button
        self.progress: ttk.Progressbar

        self._configure_style()
        self._build()
        self._bind_live_updates()
        self._on_position_mode_change()
        self._update_preview_effect()

    def _configure_style(self) -> None:
        style = ttk.Style(self.root)
        style.theme_use("clam")

        style.configure("Page.TFrame", background=BG_PAGE)
        style.configure("Card.TFrame", background=BG_CARD)
        style.configure("Card.TLabelframe", background=BG_CARD, borderwidth=1, relief="solid", bordercolor=BORDER)
        style.configure("Card.TLabelframe.Label", background=BG_CARD, foreground=FG_MAIN, font=("Segoe UI", 11, "bold"))
        style.configure("Title.TLabel", background=BG_PAGE, foreground=FG_MAIN, font=("Segoe UI", 23, "bold"))
        style.configure("SubTitle.TLabel", background=BG_PAGE, foreground=FG_SUB, font=("Segoe UI", 10))
        style.configure("Section.TLabel", background=BG_CARD, foreground=FG_MAIN, font=("Segoe UI", 12, "bold"))
        style.configure("Body.TLabel", background=BG_CARD, foreground=FG_SUB, font=("Segoe UI", 10))
        style.configure("Step.TLabel", background=BG_CARD, foreground=ACCENT, font=("Segoe UI", 10, "bold"))
        style.configure("Field.TLabel", background=BG_CARD, foreground=FG_MAIN, font=("Segoe UI", 10, "bold"))
        style.configure("Hint.TLabel", background=BG_CARD, foreground=FG_SUB, font=("Segoe UI", 9))
        style.configure("Effect.TLabel", background=BG_CARD, foreground=ACCENT, font=("Segoe UI", 9, "bold"))
        style.configure("StatusLabel.TLabel", background=BG_CARD, foreground=FG_SUB, font=("Segoe UI", 10))
        style.configure("StatusValue.TLabel", background=BG_CARD, foreground=FG_MAIN, font=("Segoe UI", 10, "bold"))
        style.configure("Primary.TButton", font=("Segoe UI", 10, "bold"), padding=(18, 9))
        style.configure("Secondary.TButton", font=("Segoe UI", 10), padding=(12, 8))
        style.configure("TEntry", fieldbackground=ENTRY_BG, bordercolor=BORDER, lightcolor=BORDER, darkcolor=BORDER)
        style.configure("TCombobox", fieldbackground=ENTRY_BG, bordercolor=BORDER, lightcolor=BORDER, darkcolor=BORDER, arrowsize=14)
        style.configure("Horizontal.TProgressbar", background=ACCENT, troughcolor="#E9EEF5", bordercolor="#E9EEF5", lightcolor=ACCENT, darkcolor=ACCENT)
        style.map("Primary.TButton", background=[("!disabled", BTN_PRIMARY_BG), ("disabled", BTN_PRIMARY_BG_DISABLED)], foreground=[("!disabled", "#FFFFFF"), ("disabled", "#FFFFFF")])
        style.map("Secondary.TButton", background=[("active", "#EEF2F7")])

    def _build(self) -> None:
        page = ttk.Frame(self.root, style="Page.TFrame", padding=20)
        page.pack(fill=tk.BOTH, expand=True)
        page.columnconfigure(0, weight=0)
        page.columnconfigure(1, weight=1)
        page.rowconfigure(2, weight=1)

        header = ttk.Frame(page, style="Page.TFrame")
        header.grid(row=0, column=0, columnspan=2, sticky=tk.EW, pady=(0, 16))
        header.columnconfigure(0, weight=1)
        ttk.Label(header, text="AIE - Airtable 图片嵌入工具", style="Title.TLabel").grid(row=0, column=0, sticky=tk.W)
        ttk.Label(header, text="把 Airtable 导出的 CSV 转成带图片预览的 Excel，适合订单、款式、样品核对。", style="SubTitle.TLabel").grid(row=1, column=0, sticky=tk.W, pady=(4, 0))

        help_card = ttk.Frame(page, style="Card.TFrame", padding=18)
        help_card.grid(row=1, column=0, rowspan=2, sticky=tk.NS, padx=(0, 16))
        help_card.configure(width=260)
        help_card.grid_propagate(False)

        ttk.Label(help_card, text="使用步骤", style="Section.TLabel").grid(row=0, column=0, sticky=tk.W)
        steps = [
            ("1", "选择 Airtable 导出的 CSV"),
            ("2", "选择包含图片链接的列"),
            ("3", "确认输出 Excel 路径"),
            ("4", "点击生成带图 Excel"),
        ]
        for index, (number, text) in enumerate(steps, start=1):
            row = ttk.Frame(help_card, style="Card.TFrame")
            row.grid(row=index, column=0, sticky=tk.EW, pady=(12 if index == 1 else 8, 0))
            ttk.Label(row, text=number, style="Step.TLabel", width=3).pack(side=tk.LEFT)
            ttk.Label(row, text=text, style="Body.TLabel", wraplength=190, justify=tk.LEFT).pack(side=tk.LEFT, fill=tk.X, expand=True)

        ttk.Label(help_card, text="提示", style="Section.TLabel").grid(row=6, column=0, sticky=tk.W, pady=(28, 8))
        ttk.Label(
            help_card,
            text="• 默认每行嵌入 1 张图片\n• Airtable 图片链接可能会过期\n• 建议导出 CSV 后尽快处理\n• CLI 仍然使用 aie embed",
            style="Body.TLabel",
            justify=tk.LEFT,
            wraplength=220,
        ).grid(row=7, column=0, sticky=tk.W)

        main = ttk.Frame(page, style="Page.TFrame")
        main.grid(row=1, column=1, rowspan=2, sticky=tk.NSEW)
        main.columnconfigure(0, weight=1)
        main.rowconfigure(2, weight=1)

        self._build_settings(main)
        self._build_log(main)
        self._build_action_bar(main)

    def _build_settings(self, parent: ttk.Frame) -> None:
        settings_card = ttk.LabelFrame(parent, text="运行设置", style="Card.TLabelframe", padding=16)
        settings_card.grid(row=0, column=0, sticky=tk.EW, pady=(0, 10))
        settings_card.columnconfigure(1, weight=1)
        settings_card.columnconfigure(2, weight=0)
        settings_card.columnconfigure(3, weight=0)

        ttk.Label(settings_card, text="输入 CSV", style="Field.TLabel").grid(row=0, column=0, sticky=tk.W, pady=7)
        ttk.Entry(settings_card, textvariable=self.input_var).grid(row=0, column=1, sticky=tk.EW, pady=7)
        ttk.Button(settings_card, text="选择文件", style="Secondary.TButton", command=self._choose_input).grid(row=0, column=2, padx=(10, 0), pady=7)
        ttk.Button(settings_card, text="加载示例 CSV", style="Secondary.TButton", command=self._load_demo_csv).grid(row=0, column=3, padx=(10, 0), pady=7)

        ttk.Label(settings_card, text="图片列", style="Field.TLabel").grid(row=1, column=0, sticky=tk.W, pady=7)
        self.column_combo = ttk.Combobox(settings_card, textvariable=self.image_column_var, state="readonly")
        self.column_combo.grid(row=1, column=1, sticky=tk.EW, pady=7)
        self.refresh_button = ttk.Button(settings_card, text="重新加载列名", style="Secondary.TButton", command=self._refresh_columns)
        self.refresh_button.grid(row=1, column=2, padx=(10, 0), pady=7)
        ttk.Label(settings_card, text="选择 Airtable 图片字段。", style="Hint.TLabel").grid(row=1, column=3, sticky=tk.W, padx=(10, 0), pady=7)

        ttk.Label(settings_card, text="输出 Excel", style="Field.TLabel").grid(row=2, column=0, sticky=tk.W, pady=7)
        ttk.Entry(settings_card, textvariable=self.output_var).grid(row=2, column=1, sticky=tk.EW, pady=7)
        ttk.Button(settings_card, text="另存为", style="Secondary.TButton", command=self._choose_output).grid(row=2, column=2, padx=(10, 0), pady=7)

        advanced_card = ttk.LabelFrame(parent, text="高级设置", style="Card.TLabelframe", padding=16)
        advanced_card.grid(row=1, column=0, sticky=tk.EW, pady=(0, 10))
        advanced_card.columnconfigure(1, weight=1)
        advanced_card.columnconfigure(3, weight=1)

        ttk.Label(advanced_card, text="图片高度", style="Field.TLabel").grid(row=0, column=0, sticky=tk.W, pady=7)
        ttk.Entry(advanced_card, textvariable=self.image_height_var, width=12).grid(row=0, column=1, sticky=tk.W, pady=7)
        ttk.Label(advanced_card, text="默认 100 像素", style="Hint.TLabel").grid(row=0, column=1, sticky=tk.W, padx=(92, 0), pady=7)

        ttk.Label(advanced_card, text="每行最多图片数", style="Field.TLabel").grid(row=0, column=2, sticky=tk.W, pady=7, padx=(18, 0))
        ttk.Entry(advanced_card, textvariable=self.max_images_var, width=12).grid(row=0, column=3, sticky=tk.W, pady=7)
        ttk.Label(advanced_card, text="默认 1", style="Hint.TLabel").grid(row=0, column=3, sticky=tk.W, padx=(92, 0), pady=7)

        ttk.Label(advanced_card, text="预览列名", style="Field.TLabel").grid(row=1, column=0, sticky=tk.W, pady=7)
        ttk.Entry(advanced_card, textvariable=self.preview_column_var).grid(row=1, column=1, sticky=tk.EW, pady=7)

        ttk.Label(advanced_card, text="预览列位置", style="Field.TLabel").grid(row=1, column=2, sticky=tk.W, pady=7, padx=(18, 0))
        self.position_mode_combo = ttk.Combobox(advanced_card, textvariable=self.preview_position_mode_var, values=POSITION_MODE_VALUES, state="readonly")
        self.position_mode_combo.grid(row=1, column=3, sticky=tk.EW, pady=7)
        self.position_mode_combo.bind("<<ComboboxSelected>>", self._on_position_mode_change)

        ttk.Label(advanced_card, text="自定义列号", style="Field.TLabel").grid(row=2, column=0, sticky=tk.W, pady=7)
        self.position_custom_entry = ttk.Entry(advanced_card, textvariable=self.preview_position_custom_var, state="disabled", width=12)
        self.position_custom_entry.grid(row=2, column=1, sticky=tk.W, pady=7)
        ttk.Label(advanced_card, text="选择“自定义列号”时填写", style="Hint.TLabel").grid(row=2, column=1, sticky=tk.W, padx=(92, 0), pady=7)

        ttk.Label(advanced_card, text="请求超时", style="Field.TLabel").grid(row=2, column=2, sticky=tk.W, pady=7, padx=(18, 0))
        ttk.Entry(advanced_card, textvariable=self.timeout_var, width=12).grid(row=2, column=3, sticky=tk.W, pady=7)
        ttk.Label(advanced_card, text="秒，默认 15", style="Hint.TLabel").grid(row=2, column=3, sticky=tk.W, padx=(92, 0), pady=7)

        ttk.Label(advanced_card, textvariable=self.preview_effect_var, style="Effect.TLabel", wraplength=760).grid(row=3, column=0, columnspan=4, sticky=tk.W, pady=(8, 0))

    def _build_log(self, parent: ttk.Frame) -> None:
        log_card = ttk.LabelFrame(parent, text="运行日志", style="Card.TLabelframe", padding=10)
        log_card.grid(row=2, column=0, sticky=tk.NSEW, pady=(0, 10))
        log_card.columnconfigure(0, weight=1)
        log_card.rowconfigure(0, weight=1)

        self.log_text = tk.Text(log_card, wrap=tk.WORD, bg="#FBFCFF", fg=FG_MAIN, relief=tk.FLAT, font=("Consolas", 10), padx=12, pady=12, insertbackground=FG_MAIN)
        self.log_text.grid(row=0, column=0, sticky=tk.NSEW)
        scrollbar = ttk.Scrollbar(log_card, orient=tk.VERTICAL, command=self.log_text.yview)
        scrollbar.grid(row=0, column=1, sticky=tk.NS)
        self.log_text.config(yscrollcommand=scrollbar.set)
        self._set_logs(["[OK] UI 已就绪。", "[OK] 请选择 CSV、图片列和输出文件，然后生成。", "[OK] 也可以点击“加载示例 CSV”快速验证。"])

    def _build_action_bar(self, parent: ttk.Frame) -> None:
        action_card = ttk.Frame(parent, style="Card.TFrame", padding=14)
        action_card.grid(row=3, column=0, sticky=tk.EW)
        action_card.columnconfigure(2, weight=1)

        self.run_button = ttk.Button(action_card, text="生成带图 Excel", style="Primary.TButton", command=self._run)
        self.run_button.grid(row=0, column=0, sticky=tk.W)
        ttk.Label(action_card, text="状态", style="StatusLabel.TLabel").grid(row=0, column=1, sticky=tk.W, padx=(16, 8))
        ttk.Label(action_card, textvariable=self.status_var, style="StatusValue.TLabel").grid(row=0, column=2, sticky=tk.W)
        self.progress = ttk.Progressbar(action_card, mode="indeterminate")
        self.progress.grid(row=1, column=0, columnspan=3, sticky=tk.EW, pady=(10, 0))

    def _bind_live_updates(self) -> None:
        watched_vars = [self.image_column_var, self.max_images_var, self.preview_column_var, self.preview_position_mode_var, self.preview_position_custom_var]
        for variable in watched_vars:
            variable.trace_add("write", self._on_live_values_changed)

    def _on_live_values_changed(self, *_args: object) -> None:
        self._update_preview_effect()

    def _on_position_mode_change(self, _event: object | None = None) -> None:
        if self.preview_position_mode_var.get() == POSITION_CUSTOM:
            self.position_custom_entry.state(["!disabled"])
        else:
            self.position_custom_entry.state(["disabled"])
            self.preview_position_custom_var.set("")
        self._update_preview_effect()

    def _set_running_state(self, running: bool) -> None:
        if running:
            self.status_var.set("处理中...")
            self.run_button.state(["disabled"])
            self.refresh_button.state(["disabled"])
            self.progress.start(10)
        else:
            self.run_button.state(["!disabled"])
            self.refresh_button.state(["!disabled"])
            self.progress.stop()

    def _choose_input(self) -> None:
        selected = filedialog.askopenfilename(title="选择 Airtable CSV", filetypes=[("CSV files", "*.csv"), ("All files", "*.*")])
        if not selected:
            return
        self.input_var.set(selected)
        self.output_var.set(suggest_output_path(selected))
        self._refresh_columns()

    def _choose_output(self) -> None:
        selected = filedialog.asksaveasfilename(title="保存 Excel 文件", defaultextension=".xlsx", initialfile=Path(self.output_var.get()).name if self.output_var.get() else "", filetypes=[("Excel files", "*.xlsx")])
        if selected:
            self.output_var.set(selected)

    def _load_demo_csv(self) -> None:
        demo_csv = find_demo_csv_path()
        if demo_csv is None:
            messagebox.showwarning("未找到示例文件", "No demo CSV found.\nExpected:\n- demo-output/sample_airtable_orders_local.csv\n- examples/sample_airtable_orders.csv")
            return
        self.input_var.set(str(demo_csv))
        self.output_var.set(suggest_output_path(str(demo_csv)))
        self._refresh_columns()
        self._set_logs([f"[OK] 已加载示例 CSV: {demo_csv}", "[OK] 图片列已刷新。"])

    def _refresh_columns(self) -> None:
        input_csv = self.input_var.get().strip()
        if not input_csv:
            messagebox.showwarning("缺少文件", "请先选择 CSV 文件。")
            return
        try:
            columns = load_image_columns(input_csv)
        except Exception as exc:
            messagebox.showerror("读取列名失败", str(exc))
            return

        self._current_columns = columns
        self.column_combo["values"] = columns
        if columns and self.image_column_var.get() not in columns:
            self.image_column_var.set(columns[0])
        self._update_preview_effect()

    def _parse_preview_position(self) -> int | None:
        return parse_preview_position(mode=self.preview_position_mode_var.get(), current_columns=self._current_columns, image_column=self.image_column_var.get().strip(), custom_value=self.preview_position_custom_var.get())

    def _update_preview_effect(self) -> None:
        try:
            max_images = max(1, int(self.max_images_var.get().strip() or "1"))
        except ValueError:
            max_images = 1

        preview_name = self.preview_column_var.get().strip() or "图片预览"
        try:
            preview_position = parse_preview_position(mode=self.preview_position_mode_var.get(), current_columns=self._current_columns, image_column=self.image_column_var.get().strip(), custom_value=self.preview_position_custom_var.get())
            preview_text = describe_preview_layout(current_columns=self._current_columns, image_column=self.image_column_var.get().strip(), preview_column_name=preview_name, max_images_per_row=max_images, preview_column_position=preview_position)
        except ValueError as exc:
            preview_text = f"预计效果：{exc}"
        self.preview_effect_var.set(preview_text)

    def _run(self) -> None:
        self._set_running_state(True)
        self.root.update_idletasks()
        try:
            options = build_pipeline_options(
                input_csv=self.input_var.get().strip(),
                image_column=self.image_column_var.get().strip(),
                output_xlsx=self.output_var.get().strip(),
                image_height=int(self.image_height_var.get().strip()),
                max_images_per_row=int(self.max_images_var.get().strip()),
                preview_column_name=self.preview_column_var.get().strip() or "图片预览",
                preview_column_position=self._parse_preview_position(),
                timeout=float(self.timeout_var.get().strip()),
            )
            summary = run_embed_pipeline(options)
        except Exception as exc:
            self._set_logs([f"[ERROR] {exc}"])
            self.status_var.set("失败")
            messagebox.showerror("运行失败", str(exc))
            self._set_running_state(False)
            return

        self._set_logs(summary.logs)
        self.status_var.set("已完成")
        self._set_running_state(False)
        messagebox.showinfo("已完成", f"Excel 已生成：\n{summary.output_path}")

    def _set_logs(self, lines: list[str]) -> None:
        self.log_text.delete("1.0", tk.END)
        self.log_text.insert(tk.END, "\n".join(lines))
        self.log_text.see(tk.END)


def launch() -> None:
    root = tk.Tk()
    AirtableImageEmbedderUI(root)
    root.mainloop()


def main() -> None:
    launch()
