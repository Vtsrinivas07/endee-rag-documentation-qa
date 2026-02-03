# Contributing to Technical Documentation Q&A System

Thank you for your interest in contributing! This document provides guidelines for contributing to this project.

## 🤝 How to Contribute

### Reporting Bugs

If you find a bug, please create an issue with:
- Clear description of the problem
- Steps to reproduce
- Expected vs actual behavior
- System information (OS, Python version, etc.)
- Error messages or logs

### Suggesting Enhancements

We welcome feature requests! Please include:
- Clear description of the enhancement
- Use case and motivation
- Example implementation (if applicable)

### Pull Requests

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/YourFeature`)
3. Make your changes
4. Write or update tests if applicable
5. Update documentation
6. Commit with clear messages (`git commit -m 'Add YourFeature'`)
7. Push to your fork (`git push origin feature/YourFeature`)
8. Open a Pull Request

## 📝 Development Setup

### Prerequisites
- Python 3.8+
- Docker and Docker Compose
- Git

### Setup Steps

1. Clone your fork:
```bash
git clone https://github.com/YOUR_USERNAME/endee-rag-system.git
cd endee-rag-system
```

2. Create virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
pip install -r requirements-dev.txt  # If you create one
```

4. Start Endee:
```bash
docker-compose up -d
```

5. Run tests:
```bash
python -m pytest  # If you add tests
```

## 🎨 Code Style

- Follow PEP 8 guidelines
- Use meaningful variable and function names
- Add docstrings to all functions and classes
- Keep functions focused and small
- Add type hints where applicable

Example:
```python
def process_document(file_path: str, chunk_size: int = 512) -> List[DocumentChunk]:
    """
    Process a document and create chunks.
    
    Args:
        file_path: Path to the document file
        chunk_size: Maximum size of each chunk
        
    Returns:
        List of DocumentChunk objects
    """
    # Implementation
    pass
```

## 🧪 Testing

If you add new features, please include tests:

```python
def test_document_chunking():
    processor = DocumentProcessor(chunk_size=100)
    chunks = processor.chunk_text("Your test text here...")
    assert len(chunks) > 0
    assert all(len(chunk) <= 100 for chunk in chunks)
```

## 📚 Documentation

- Update README.md if you change functionality
- Add docstrings to new functions
- Update inline comments for complex logic
- Create examples for new features

## 🔍 Code Review Process

1. Maintainer reviews your PR
2. Feedback is provided if changes needed
3. Once approved, PR is merged
4. Your contribution is acknowledged!

## 💡 Ideas for Contributions

### Easy
- Add more sample documents
- Improve error messages
- Add input validation
- Enhance CLI help messages

### Medium
- Add support for PDF files
- Implement caching layer
- Add configuration file support
- Create web UI

### Advanced
- Add hybrid search (keyword + semantic)
- Implement query optimization
- Add support for other embedding models
- Create monitoring dashboard

## 📜 License

By contributing, you agree that your contributions will be licensed under the MIT License.

## 🙋 Questions?

Feel free to open an issue for any questions about contributing!
