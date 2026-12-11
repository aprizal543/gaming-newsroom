# Design Tokens

| Token | Value | Use |
|---|---|---|
| `--bg` | `#080F1F` | App canvas |
| `--sidebar` | `#0C1528` | Navigation surface |
| `--surface` | `#111E35` | Panels and cards |
| `--surface-raised` | `#14223C` | Hover/raised surface |
| `--border` | `#243654` | Panel and table separators |
| `--blue` | `#2563EB` | Primary action |
| `--electric` | `#38BDF8` | Focus, selected state, emphasis |
| `--cyan` | `#22D3EE` | Limited operational accent |
| `--text` | `#F1F5F9` | Primary text |
| `--muted` | `#94A3B8` | Secondary text |
| `--subtle` | `#8796AA` | Supporting labels, requires contrast review at small size |
| `--green` | `#4ADE80` | Success |
| `--amber` | `#FBBF24` | Needs attention |
| `--red` | `#FB7185` | Failure/rejection |
| `--violet` | `#A5B4FC` | Secondary category emphasis |

Spacing uses 4px units, with common steps 4/8/12/16/24/32. Interactive target heights are at least 34px for primary controls; dense row actions are 27px and are flagged for further touch-size review.

Typography uses system UI fonts and a small mono stack for identifiers only. Display scale: 27–34px; section heading: 13px; body controls/data: 9–12px. Small captions below 10px need contrast and zoom testing before production use.
