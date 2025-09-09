# NoteBot Zettelkasten - AI-Powered Intelligent Note Management System

Transform your raw notes into a beautifully organized, interconnected knowledge management system using AI and Zettelkasten methodology.

## 🎯 What It Does

NoteBot Zettelkasten takes your messy text notes and automatically:
- **Organizes** them into topic-based folders with sequential IDs
- **Enhances** content into professional Markdown format
- **Tags** notes with hierarchical, AI-generated tags
- **Links** related notes using semantic similarity analysis
- **Tracks** changes and only processes modified content
- **Scales** to handle hundreds or thousands of notes efficiently

## 🌟 Key Features

### 📁 **Smart Organization**
- **Sequential IDs**: `ai-research-001.md`, `productivity-002.md`
- **Topic Extraction**: AI determines main topics from content
- **Folder Structure**: Automatic organization by topic
- **Topic Normalization**: Maps similar topics (`AI Research` → `AI`)

### 🔗 **Intelligent Linking**
- **Semantic Analysis**: Links notes with 60%+ concept similarity
- **Three Link Types**:
  - **Strong Links** (80%+): `[[related-note]]`
  - **Weak Links** (70-80%): `[see also: related-note]`
  - **Question Links** (60-70%): `[explore: related-note]`
- **Bidirectional**: Creates connections in both directions

### 🏷️ **Auto-Tagging System**
- **Hierarchical Tags**: `#ai/machine-learning`, `#productivity/gtd`
- **Maximum 5 tags** per note for optimal organization
- **Smart Categorization**: Balances specificity with usefulness

### 📊 **Processing Intelligence**
- **Change Detection**: Only processes modified files
- **Content Hashing**: Detects actual content changes
- **Metadata Tracking**: Comprehensive processing history
- **Batch Processing**: Efficient handling of large note collections

## 🛠️ Installation & Setup

### Prerequisites
- **Python 3.8+**
- **Ollama** installed and running
- **Qwen3:4b model** (or compatible model)

### Quick Setup

1. **Install Ollama**
   ```bash
   # Download from https://ollama.ai
   # Or use package manager
   ```

2. **Download the Model**
   ```bash
   ollama pull qwen3:4b
   ```

3. **Configure Paths**
   Edit the global configs in the script:
   ```python
   OLLAMA_PATH = r"C:\Users\yourusername\AppData\Local\Programs\Ollama\ollama.exe"
   DEFAULT_INPUT_FOLDER = Path(r"C:\path\to\your\notes")
   DEFAULT_OUTPUT_FOLDER = DEFAULT_INPUT_FOLDER / "Zettelkasten"
   ```

4. **Install Dependencies**
   ```bash
   pip install requests pathlib
   ```

## 🚀 Usage Guide

### Basic Commands

#### Process All Notes (Recommended Daily)
```bash
python notebot_zettelkasten.py
```

#### Process Specific Folder
```bash
python notebot_zettelkasten.py "path/to/notes/folder"
```

#### Process Single File
```bash
python notebot_zettelkasten.py "note.txt" "output.md"
```

### Advanced Options
```bash
python notebot_zettelkasten.py --help
```

## 📂 File Structure

### Input Structure
```
Notes/
├── meeting_notes_2024.txt
├── ai_research_ideas.txt
├── productivity_tips.txt
└── business_strategy.txt
```

### Output Structure
```
Zettelkasten/
├── AI/
│   ├── ai-research-001.md
│   ├── ai-machine-learning-002.md
│   └── ai-neural-networks-003.md
├── Productivity/
│   ├── productivity-gtd-001.md
│   ├── productivity-time-management-002.md
│   └── productivity-focus-003.md
├── Business/
│   ├── business-strategy-001.md
│   └── business-startups-002.md
├── Logs/
│   └── 20240909_143000_zettelkasten.log
└── .notebot_processing_log.json
```

## 📄 Note Format

Each processed note follows this structure:

```markdown
---
id: ai-research-001
topic: AI
tags: ['#ai/research', '#machine-learning/nlp', '#methodology']
created: 2024-09-09T14:30:00.123456
source: ai_research_ideas.txt
---

# Transformer Architecture Research

## Summary
Comprehensive analysis of transformer architectures and their applications in natural language processing, focusing on attention mechanisms and scaling laws.

## Key Concepts
- Attention mechanisms
- Self-attention vs cross-attention
- Positional encoding strategies
- Scaling laws for language models

## Research Methodology
[Enhanced content with proper formatting...]

## Next Steps
- Implement basic transformer from scratch
- Compare different attention mechanisms
- Research computational efficiency improvements

## Related Notes

**Directly Related:**
- [[ai-neural-networks-003]]
- [[ai-machine-learning-002]]

**See Also:**
- [see also: productivity-research-methods-001]

**Explore:**
- [explore: business-ai-applications-001]
```

## ⚙️ Configuration Options

### Model Configuration
```python
MODEL_NAME = "qwen3:4b"  # Change model here
SIMILARITY_THRESHOLD = 0.60  # Adjust linking sensitivity
MAX_TAGS_PER_NOTE = 5  # Maximum tags per note
```

### Topic Normalization
Add custom topic mappings:
```python
topic_mappings = {
    "artificial intelligence": "AI",
    "machine learning": "AI",
    "productivity": "Productivity",
    "time management": "Productivity",
    # Add your custom mappings
}
```

## 🔄 Daily Automation

### Windows Task Scheduler
1. Open Task Scheduler
2. Create Basic Task
3. Set trigger: Daily at preferred time
4. Action: Start a program
5. Program: `python`
6. Arguments: `"path/to/notebot_zettelkasten.py"`

### macOS/Linux Cron
```bash
# Edit crontab
crontab -e

# Add daily run at 9 AM
0 9 * * * /usr/bin/python3 /path/to/notebot_zettelkasten.py
```

### Batch Script (Windows)
```batch
@echo off
cd /d "C:\path\to\your\script"
python notebot_zettelkasten.py
pause
```

## 📊 Performance & Scalability

### Processing Speed
- **Small notes** (< 500 words): ~10-15 seconds
- **Medium notes** (500-2000 words): ~20-30 seconds
- **Large notes** (2000+ words): ~30-45 seconds

### Scalability
- **Handles 1000+ notes** efficiently
- **Incremental processing** only updates changed files
- **Memory efficient** - processes one note at a time
- **Concurrent safe** - can run multiple instances on different folders

### Resource Requirements
- **RAM**: 2-4 GB for model + processing
- **Storage**: ~10-50 MB per 1000 processed notes
- **CPU**: Higher-end CPU recommended for faster AI processing

## 🔧 Troubleshooting

### Common Issues

#### Ollama Connection Failed
```bash
# Check if Ollama is running
ollama list

# Start Ollama service if needed
ollama serve
```

#### Model Not Found
```bash
# Download the model
ollama pull qwen3:4b

# List available models
ollama list
```

#### Permission Errors
- Ensure write permissions for output folder
- Run as administrator if needed (Windows)
- Check file locks from other applications

#### Empty Output
- Check model responses in logs
- Verify input file encoding (should be UTF-8)
- Ensure input files contain substantial content

### Debug Mode
Enable verbose logging by modifying the script:
```python
logging.basicConfig(level=logging.DEBUG)
```

## 🎯 Best Practices

### Note-Taking Tips
1. **Write descriptive titles** - helps topic extraction
2. **Include context** - mention relevant background
3. **Use clear language** - aids AI processing
4. **Regular processing** - run daily for best results

### Organization Strategy
1. **Start with broad topics** - let the system refine over time
2. **Review generated tags** - adjust topic mappings as needed
3. **Use the links** - regularly explore related notes
4. **Maintain consistency** - stick to your note-taking format

### Maintenance
1. **Weekly review** - check processing logs
2. **Topic cleanup** - merge similar topics periodically
3. **Link validation** - verify semantic links make sense
4. **Backup regularly** - keep copies of your Zettelkasten

## 🔮 Advanced Features

### Custom Prompts
Modify the AI prompts for different output styles:
```python
def build_enhanced_prompt(notes: str) -> str:
    # Customize this function for your preferred output format
```

### Integration Possibilities
- **Obsidian**: Output compatible with Obsidian vault structure
- **Logseq**: Adjust format for Logseq compatibility
- **Notion**: Export to Notion-compatible markdown
- **GitHub**: Version control your knowledge base

### API Extensions
The system can be extended to:
- **Web interface** for remote processing
- **Mobile app integration** for on-the-go note capture
- **Cloud storage sync** for multi-device access
- **Collaborative features** for team knowledge management

## 📈 Metrics & Analytics

### Processing Metrics
The system tracks:
- **Notes processed per day**
- **Topic distribution**
- **Link density** (connections per note)
- **Tag frequency**
- **Processing time trends**

### Knowledge Graph Insights
- **Most connected notes** (knowledge hubs)
- **Orphaned notes** (need more connections)
- **Topic clusters** (related knowledge areas)
- **Growth patterns** (how your knowledge evolves)

## 🤝 Contributing

### Feature Requests
- Open issues on GitHub for new features
- Provide detailed use cases and examples
- Consider backward compatibility

### Custom Models
Test with different models:
- `mistral:latest` - Good alternative to Qwen
- `llama2:13b` - Higher quality, slower processing
- `codellama:7b` - Better for technical notes

## 📚 Additional Resources

### Zettelkasten Method
- [Zettelkasten.de](https://zettelkasten.de/) - Comprehensive guide
- [How to Take Smart Notes](https://www.amazon.com/How-Take-Smart-Notes-Nonfiction/dp/1542866502) - Sönke Ahrens

### AI & Knowledge Management
- [Building a Second Brain](https://www.buildingasecondbrain.com/) - Tiago Forte
- [Obsidian Documentation](https://help.obsidian.md/) - Digital Zettelkasten tools

### Technical Documentation
- [Ollama Documentation](https://github.com/jmorganca/ollama) - AI model management
- [Markdown Guide](https://www.markdownguide.org/) - Markdown syntax reference

## 📄 License

This project is released under the MIT License. Feel free to modify and distribute according to your needs.

## 💬 Support

For questions, issues, or feature requests:
1. Check the troubleshooting section
2. Review existing GitHub issues
3. Create a new issue with detailed information
4. Join our community discussions

---

**Happy note-taking! 📝✨**

*Transform your thoughts into an interconnected web of knowledge with NoteBot Zettelkasten.*