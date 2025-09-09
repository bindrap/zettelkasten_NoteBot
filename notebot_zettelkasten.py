#!/usr/bin/env python3
"""
NoteBot Zettelkasten - AI-Powered Intelligent Note Management System

Features:
- Converts raw text notes into beautifully formatted Markdown
- Auto-generates topics and organizes notes into topic folders
- Creates semantic links between related notes
- Auto-generates hierarchical tags
- Tracks processing with modification dates
- Daily automated processing

Usage:
  # Process all notes (recommended daily run)
  python notebot_zettelkasten.py
  
  # Process specific folder
  python notebot_zettelkasten.py "path/to/notes_folder"
  
  # Process single file
  python notebot_zettelkasten.py "path/to/note.txt" "path/to/output.md"
"""

import subprocess
import os
import time
import logging
import argparse
import json
import re
from datetime import datetime
from pathlib import Path
import sys
from typing import Dict, List, Tuple, Set
import hashlib
from dataclasses import dataclass, asdict
from collections import defaultdict

# === Global Configs ===
OLLAMA_PATH = r"C:\Users\bindrap\AppData\Local\Programs\Ollama\ollama.exe"
DEFAULT_INPUT_FOLDER = Path(r"C:\Users\bindrap\Documents\zettelkasten_NoteBot\Notes")
DEFAULT_OUTPUT_FOLDER = DEFAULT_INPUT_FOLDER / "Zettelkasten"
MODEL_NAME = "gemma3:1b"           #"qwen3:4b"
SIMILARITY_THRESHOLD = 0.60  # 60% similarity for linking
MAX_TAGS_PER_NOTE = 5

@dataclass
class NoteMetadata:
    """Metadata for tracking note processing"""
    file_path: str
    topic: str
    note_id: str
    tags: List[str]
    processed_date: str
    last_modified: str
    content_hash: str
    related_notes: List[str] = None
    
    def __post_init__(self):
        if self.related_notes is None:
            self.related_notes = []

class ProcessingTracker:
    """Tracks which notes have been processed and when"""
    
    def __init__(self, base_folder: Path):
        self.base_folder = Path(base_folder)
        self.tracker_file = self.base_folder / ".notebot_processing_log.json"
        self.processed_notes: Dict[str, NoteMetadata] = {}
        self.load_tracking_data()
    
    def load_tracking_data(self):
        """Load existing tracking data"""
        if self.tracker_file.exists():
            try:
                with self.tracker_file.open('r', encoding='utf-8') as f:
                    data = json.load(f)
                    for file_path, metadata in data.items():
                        self.processed_notes[file_path] = NoteMetadata(**metadata)
                logging.info(f"Loaded tracking data for {len(self.processed_notes)} notes")
            except Exception as e:
                logging.warning(f"Could not load tracking data: {e}")
    
    def save_tracking_data(self):
        """Save tracking data to file"""
        try:
            self.tracker_file.parent.mkdir(parents=True, exist_ok=True)
            data = {path: asdict(metadata) for path, metadata in self.processed_notes.items()}
            with self.tracker_file.open('w', encoding='utf-8') as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
            logging.info(f"Saved tracking data for {len(self.processed_notes)} notes")
        except Exception as e:
            logging.error(f"Could not save tracking data: {e}")
    
    def needs_processing(self, file_path: Path, content_hash: str) -> bool:
        """Check if a file needs processing based on modification date and content"""
        file_path_str = str(file_path)
        
        if file_path_str not in self.processed_notes:
            return True
        
        metadata = self.processed_notes[file_path_str]
        
        # Check if content has changed
        if metadata.content_hash != content_hash:
            return True
        
        # Check if file was modified after last processing
        try:
            file_mtime = datetime.fromtimestamp(file_path.stat().st_mtime).isoformat()
            if file_mtime > metadata.processed_date:
                return True
        except:
            return True
        
        return False
    
    def mark_processed(self, file_path: Path, metadata: NoteMetadata):
        """Mark a file as processed with its metadata"""
        self.processed_notes[str(file_path)] = metadata
        self.save_tracking_data()

class TopicExtractor:
    """Extracts and normalizes topics from note content"""
    
    def __init__(self):
        self.topic_mappings = self._load_topic_mappings()
    
    def _load_topic_mappings(self) -> Dict[str, str]:
        """Load or create topic normalization mappings"""
        # This could be expanded to load from a config file
        return {
            "ai": "AI",
            "artificial intelligence": "AI",
            "machine learning": "AI",
            "ml": "AI",
            "deep learning": "AI",
            "productivity": "Productivity",
            "gtd": "Productivity",
            "time management": "Productivity",
            "business": "Business",
            "entrepreneurship": "Business",
            "startup": "Business",
            "health": "Health",
            "fitness": "Health",
            "wellness": "Health",
            "philosophy": "Philosophy",
            "psychology": "Psychology",
            "programming": "Programming",
            "coding": "Programming",
            "software": "Programming",
            "development": "Programming"
        }
    
    def extract_topic(self, content: str, title: str = "") -> str:
        """Extract main topic from content using AI"""
        
        prompt = f"""<|im_start|>system
You are a topic classification expert. Extract the main topic from the given content.

Rules:
- Return ONLY the topic name, nothing else
- Use 1-2 words maximum
- Be specific enough to be useful but general enough to group related notes
- For multiple topics, combine with hyphens (e.g., "AI-Healthcare")
- Use title case (e.g., "Machine-Learning", "Business-Strategy")
- Common topics: AI, Business, Health, Productivity, Philosophy, Psychology, Programming, Science, Finance, Travel, Education
<|im_end|>

<|im_start|>user
Title: {title}

Content: {content[:1000]}...

Extract the main topic:
<|im_end|>

<|im_start|>assistant
"""
        
        try:
            result = ollama_query(prompt, timeout=30)
            topic = result.strip().title()
            
            # Normalize the topic
            topic_lower = topic.lower()
            if topic_lower in self.topic_mappings:
                topic = self.topic_mappings[topic_lower]
            
            # Clean up topic name for filesystem
            topic = re.sub(r'[^\w\-]', '-', topic)
            topic = re.sub(r'-+', '-', topic).strip('-')
            
            return topic if topic else "General"
        except Exception as e:
            logging.warning(f"Topic extraction failed: {e}")
            return "General"

class TagGenerator:
    """Generates hierarchical tags for notes"""
    
    def generate_tags(self, content: str, topic: str) -> List[str]:
        """Generate relevant tags for the content"""
        
        prompt = f"""<|im_start|>system
You are a tagging expert. Generate relevant hierarchical tags for note content.

Rules:
- Return ONLY the tags, one per line
- Maximum {MAX_TAGS_PER_NOTE} tags
- Use hierarchical format: #category/subcategory
- Keep hierarchy maximum 2-3 levels deep
- Be specific but not overly narrow
- Focus on concepts, methodologies, and key themes
- Main topic is: {topic}

Examples:
#productivity/gtd
#ai/machine-learning
#business/strategy
#health/fitness/strength-training
<|im_end|>

<|im_start|>user
Topic: {topic}

Content: {content[:1500]}...

Generate tags:
<|im_end|>

<|im_start|>assistant
"""
        
        try:
            result = ollama_query(prompt, timeout=30)
            tags = []
            for line in result.strip().split('\n'):
                tag = line.strip()
                if tag.startswith('#') and len(tags) < MAX_TAGS_PER_NOTE:
                    tags.append(tag)
            return tags[:MAX_TAGS_PER_NOTE]
        except Exception as e:
            logging.warning(f"Tag generation failed: {e}")
            return [f"#{topic.lower()}"]

class SemanticLinker:
    """Creates semantic links between notes"""
    
    def __init__(self):
        self.note_embeddings = {}
    
    def extract_key_concepts(self, content: str) -> List[str]:
        """Extract key concepts from content for linking"""
        
        prompt = f"""<|im_start|>system
Extract key concepts from the content that could be linked to other notes.

Rules:
- Return ONLY the concepts, one per line
- Maximum 10 concepts
- Focus on: main ideas, methodologies, tools, frameworks, important terms
- Use 1-3 words per concept
- No explanations or extra text
<|im_end|>

<|im_start|>user
Extract key concepts from:

{content[:1000]}...
<|im_end|>

<|im_start|>assistant
"""
        
        try:
            result = ollama_query(prompt, timeout=30)
            concepts = []
            for line in result.strip().split('\n'):
                concept = line.strip()
                if concept and len(concept.split()) <= 3:
                    concepts.append(concept.lower())
            return concepts[:10]
        except Exception as e:
            logging.warning(f"Concept extraction failed: {e}")
            return []
    
    def calculate_similarity(self, concepts1: List[str], concepts2: List[str]) -> float:
        """Calculate similarity between two sets of concepts"""
        if not concepts1 or not concepts2:
            return 0.0
        
        set1 = set(concepts1)
        set2 = set(concepts2)
        
        intersection = len(set1.intersection(set2))
        union = len(set1.union(set2))
        
        return intersection / union if union > 0 else 0.0
    
    def find_related_notes(self, current_concepts: List[str], all_notes: Dict[str, List[str]]) -> List[Tuple[str, str]]:
        """Find related notes based on concept similarity"""
        related = []
        
        for note_id, concepts in all_notes.items():
            similarity = self.calculate_similarity(current_concepts, concepts)
            
            if similarity >= SIMILARITY_THRESHOLD:
                if similarity >= 0.8:
                    link_type = "strong"
                elif similarity >= 0.7:
                    link_type = "weak"
                else:
                    link_type = "question"
                
                related.append((note_id, link_type))
        
        return related

def setup_logging(base_folder: Path):
    """Configure logging"""
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    log_dir = base_folder / "Logs"
    log_dir.mkdir(parents=True, exist_ok=True)
    
    log_file = log_dir / f"{timestamp}_zettelkasten.log"
    logging.basicConfig(
        filename=log_file,
        level=logging.INFO,
        format='[%(asctime)s] %(levelname)s: %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )
    
    # Also log to console
    console_handler = logging.StreamHandler()
    console_handler.setLevel(logging.INFO)
    formatter = logging.Formatter('[%(levelname)s] %(message)s')
    console_handler.setFormatter(formatter)
    logging.getLogger().addHandler(console_handler)
    
    return log_file

def ensure_model():
    """Check if model exists, download if not"""
    logging.info(f"Checking model '{MODEL_NAME}'...")
    try:
        result = subprocess.run([OLLAMA_PATH, "list"], capture_output=True, text=True, check=True)
        
        models = []
        for line in result.stdout.strip().splitlines()[1:]:
            parts = line.split()
            if parts:
                models.append(parts[0])
        
        if MODEL_NAME not in models:
            logging.info(f"Downloading model '{MODEL_NAME}'...")
            subprocess.run([OLLAMA_PATH, "pull", MODEL_NAME], check=True)
            logging.info(f"Model '{MODEL_NAME}' downloaded successfully")
        else:
            logging.info(f"Model '{MODEL_NAME}' is available")
        
        return True
    except Exception as e:
        logging.error(f"Model check failed: {e}")
        return False

def ollama_query(prompt: str, timeout: int = 60) -> str:
    """Query Ollama with error handling"""
    try:
        import requests
        response = requests.post(
            "http://localhost:11434/api/generate",
            json={
                "model": MODEL_NAME,
                "prompt": prompt,
                "stream": False,
                "options": {"temperature": 0.1}
            },
            timeout=timeout
        )
        response.raise_for_status()
        result = response.json()
        return result.get("response", "").strip()
    except:
        # Fallback to CLI
        try:
            result = subprocess.run(
                [OLLAMA_PATH, "run", MODEL_NAME],
                input=prompt.encode(),
                capture_output=True,
                timeout=timeout
            )
            return result.stdout.decode().strip()
        except Exception as e:
            logging.error(f"Ollama query failed: {e}")
            return ""

def get_content_hash(content: str) -> str:
    """Generate hash of content for change detection"""
    return hashlib.md5(content.encode('utf-8')).hexdigest()

def get_next_note_id(topic_folder: Path, topic: str) -> str:
    """Get next sequential ID for topic"""
    existing_files = list(topic_folder.glob(f"{topic.lower()}-*.md"))
    
    if not existing_files:
        return f"{topic.lower()}-001"
    
    # Extract numbers and find the highest
    numbers = []
    for file in existing_files:
        match = re.search(r'-(\d+)\.md$', file.name)
        if match:
            numbers.append(int(match.group(1)))
    
    next_num = max(numbers) + 1 if numbers else 1
    return f"{topic.lower()}-{next_num:03d}"

def build_enhanced_prompt(notes: str) -> str:
    """Build prompt for note enhancement"""
    return f"""<|im_start|>system
You are a professional note formatter and knowledge organizer.
Convert raw notes into clean, well-structured Markdown for a Zettelkasten system.

Rules:
- Output ONLY valid Markdown
- Start with a clear, descriptive title (# Title)
- Add a brief summary section if the content is substantial
- Use proper Markdown structure (headers, lists, code blocks)
- Preserve all important information
- Fix grammar and spelling while maintaining original meaning
- Add a "Key Concepts" section highlighting main ideas
- End with "Next Steps" or "Questions" if appropriate
- Do NOT add tags or links - these will be added automatically
<|im_end|>

<|im_start|>user
Enhance these raw notes into professional Markdown:

{notes}
<|im_end|>

<|im_start|>assistant
"""

def process_single_note(
    input_path: Path,
    output_folder: Path,
    tracker: ProcessingTracker,
    topic_extractor: TopicExtractor,
    tag_generator: TagGenerator,
    linker: SemanticLinker
) -> Tuple[bool, NoteMetadata]:
    """Process a single note file"""
    
    try:
        # Read content
        with input_path.open('r', encoding='utf-8') as f:
            content = f.read()
        
        content_hash = get_content_hash(content)
        
        # Check if processing needed
        if not tracker.needs_processing(input_path, content_hash):
            logging.info(f"Skipping {input_path.name} (already processed)")
            return False, None
        
        logging.info(f"Processing {input_path.name}...")
        
        # Extract topic
        topic = topic_extractor.extract_topic(content, input_path.stem)
        
        # Create topic folder
        topic_folder = output_folder / topic
        topic_folder.mkdir(parents=True, exist_ok=True)
        
        # Get note ID
        note_id = get_next_note_id(topic_folder, topic)
        output_path = topic_folder / f"{note_id}.md"
        
        # Enhance content
        enhanced_content = ollama_query(build_enhanced_prompt(content))
        
        if not enhanced_content.strip():
            logging.warning(f"Empty output for {input_path.name}")
            return False, None
        
        # Generate tags
        tags = tag_generator.generate_tags(content, topic)
        
        # Extract concepts for linking
        concepts = linker.extract_key_concepts(content)
        
        # Build final markdown with metadata
        frontmatter = f"""---
id: {note_id}
topic: {topic}
tags: {tags}
created: {datetime.now().isoformat()}
source: {input_path.name}
---

"""
        
        final_content = frontmatter + enhanced_content
        
        # Save file
        with output_path.open('w', encoding='utf-8') as f:
            f.write(final_content)
        
        # Create metadata
        metadata = NoteMetadata(
            file_path=str(output_path),
            topic=topic,
            note_id=note_id,
            tags=tags,
            processed_date=datetime.now().isoformat(),
            last_modified=datetime.fromtimestamp(input_path.stat().st_mtime).isoformat(),
            content_hash=content_hash
        )
        
        logging.info(f"✅ Created {output_path}")
        return True, metadata
        
    except Exception as e:
        logging.error(f"Failed to process {input_path}: {e}")
        return False, None

def add_related_notes_section(file_path: Path, related_notes: List[Tuple[str, str]]):
    """Add related notes section to existing note"""
    try:
        with file_path.open('r', encoding='utf-8') as f:
            content = f.read()
        
        # Remove existing related notes section
        content = re.sub(r'\n## Related Notes.*?(?=\n## |\n# |$)', '', content, flags=re.DOTALL)
        
        if related_notes:
            related_section = "\n\n## Related Notes\n\n"
            
            strong_links = [note for note, link_type in related_notes if link_type == "strong"]
            weak_links = [note for note, link_type in related_notes if link_type == "weak"]
            question_links = [note for note, link_type in related_notes if link_type == "question"]
            
            if strong_links:
                related_section += "**Directly Related:**\n"
                for note in strong_links:
                    related_section += f"- [[{note}]]\n"
                related_section += "\n"
            
            if weak_links:
                related_section += "**See Also:**\n"
                for note in weak_links:
                    related_section += f"- [see also: {note}]\n"
                related_section += "\n"
            
            if question_links:
                related_section += "**Explore:**\n"
                for note in question_links:
                    related_section += f"- [explore: {note}]\n"
            
            content += related_section
        
        with file_path.open('w', encoding='utf-8') as f:
            f.write(content)
        
        logging.info(f"Updated links for {file_path.name}")
        
    except Exception as e:
        logging.error(f"Failed to update links for {file_path}: {e}")

def main():
    parser = argparse.ArgumentParser(description='Zettelkasten Note Management System')
    parser.add_argument('input', nargs='?', default=None, help='Input file or folder')
    parser.add_argument('output', nargs='?', default=None, help='Output location')
    
    args = parser.parse_args()
    
    # Setup paths
    if args.input:
        input_path = Path(args.input)
        output_folder = Path(args.output) if args.output else DEFAULT_OUTPUT_FOLDER
    else:
        input_path = DEFAULT_INPUT_FOLDER
        output_folder = DEFAULT_OUTPUT_FOLDER
    
    # Setup logging
    log_file = setup_logging(output_folder)
    logging.info(f"Starting Zettelkasten processing - Log: {log_file}")
    
    # Ensure model is available
    if not ensure_model():
        logging.error("Cannot proceed without model")
        sys.exit(1)
    
    # Initialize components
    tracker = ProcessingTracker(output_folder)
    topic_extractor = TopicExtractor()
    tag_generator = TagGenerator()
    linker = SemanticLinker()
    
    processed_count = 0
    all_concepts = {}  # note_id -> concepts for linking
    
    # Process files
    if input_path.is_file():
        # Single file
        success, metadata = process_single_note(
            input_path, output_folder, tracker, topic_extractor, tag_generator, linker
        )
        if success:
            tracker.mark_processed(input_path, metadata)
            processed_count = 1
    else:
        # Process folder
        txt_files = list(input_path.glob("*.txt")) if input_path.exists() else []
        md_files = []
        
        # Find modified markdown files
        for md_file in output_folder.rglob("*.md"):
            if tracker.needs_processing(md_file, get_content_hash(md_file.read_text(encoding='utf-8'))):
                md_files.append(md_file)
        
        logging.info(f"Found {len(txt_files)} new text files and {len(md_files)} modified markdown files")
        
        # Process text files first
        for txt_file in txt_files:
            success, metadata = process_single_note(
                txt_file, output_folder, tracker, topic_extractor, tag_generator, linker
            )
            if success:
                tracker.mark_processed(txt_file, metadata)
                processed_count += 1
                
                # Store concepts for linking
                with Path(metadata.file_path).open('r', encoding='utf-8') as f:
                    content = f.read()
                concepts = linker.extract_key_concepts(content)
                all_concepts[metadata.note_id] = concepts
    
    # Update links for all notes
    if all_concepts:
        logging.info("Updating note links...")
        for note_id, concepts in all_concepts.items():
            related = linker.find_related_notes(concepts, {k: v for k, v in all_concepts.items() if k != note_id})
            
            if related:
                # Find the note file
                for metadata in tracker.processed_notes.values():
                    if metadata.note_id == note_id:
                        add_related_notes_section(Path(metadata.file_path), related)
                        metadata.related_notes = [note for note, _ in related]
                        break
    
    logging.info(f"✅ Processing complete: {processed_count} notes processed")
    print(f"🎉 Zettelkasten processing complete! Processed {processed_count} notes.")
    print(f"📁 Notes organized in: {output_folder}")
    print(f"📝 Log saved to: {log_file}")

if __name__ == "__main__":
    main()