def format_deadline(days):
    if days < 0:
        count = abs(days)
        return f"Overdue by {count} day{'s' if count != 1 else ''}"
    elif days == 0:
        return "Due today"
    elif days == 1:
        return "Due tomorrow"
    else:
        return f"Due in {days} days"



def format_briefing(today, tasks, indices, tip, news):
    lines = [
        f"☀️ Good morning!",
        f"{today}",
        "",
        "📋 TODAY'S PRIORITIES",
        ""
    ]

    for rank, index in enumerate(indices, start=1):
        task = tasks[index]
        deadline = format_deadline(task["days_until_due"])

        lines.append(f"{rank}. {task['name']}")
        lines.append(f"   Priority: {task['priority'].capitalize()}")
        lines.append(f"   {deadline}")
        lines.append("")

    if not indices:
        lines.append("No pending tasks.")
        lines.append("")

    lines.append("💡 PRODUCTIVITY TIP")
    lines.append(tip)
    lines.append("")

    lines.append("📰 TECHNOLOGY HEADLINES")
    lines.append("")

    for article in news[:3]:
        lines.append(f"• {article['title']}")
        lines.append(article["link"])
        lines.append("")

    if not news:
        lines.append("Headlines unavailable this morning.")

    return "\n".join(lines)


