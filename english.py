"""Translate fixed UI strings before injecting user data."""
STRINGS = {
    'lang="zh-CN"': 'lang="en"',
    "对稿 · CueWeave": "CueWeave",
    "仅在本机处理　/　离线校对": "Offline review · On this device",
    "导出字幕": "Export SRT",
    "先点时间回听，再决定保留口播还是采用原稿。右侧字幕可直接修改。":
        "Click a time to listen. Use the script or edit the subtitle on the right.",
    "差异只供参考，未改动的行按识别结果导出。导出保留原时间，漏读提示不会自动补进字幕。关闭前请先导出，修改只保存在当前页面。":
        "Differences are suggestions. Export keeps original timing and untouched lines. Missing phrases are not automatically added. Export before closing to save edits.",
    "没有待确认的差异，可以查看全部字幕。": "No pending differences. See All to review the full transcript.",
    "还没有确认过的行": "No lines reviewed yet",
    "无法播放，请选择对应的本机音频或视频。": "Choose a playable local audio or video file.",
    "有空字幕，请补全后再导出。": "Fill empty subtitles before export.",
    "前面可能漏了「": "Possibly skipped before this line “",
    "」": "”",
    "待确认的差异已清空": "All caught up",
    "'还有 '+todo+' 处差异待确认'": "todo+' to review'",
    "要导出的字幕 · 可改字": "Subtitle · Editable",
    "切换试听文件": "Change media",
    "选本机音视频": "Choose media",
    "停止试听": "Stop",
    "用原稿": "Use script",
    "原稿": "Script",
    "全部": "All",
    "回听": "Listen",
    "待确认": "Pending",
    "已确认": "Reviewed",
    "选择": "Decision",
    "可能漏读": "Check gap",
    "文字不同": "Different",
    "稿中无对应文字": "No script match",
    "编辑字幕": "Edit subtitle",
    "确认右侧": "Keep edit",
    "撤销确认": "Undo",
    "字幕不能为空": "Enter a subtitle",
    "还原": "Reset",
}


def translate(template):
    for key in sorted(STRINGS, key=len, reverse=True):
        template = template.replace(key, STRINGS[key])
    return template
