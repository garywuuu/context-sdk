# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [0.1.0] - 2025-01-XX (Unreleased)

### Added
- Initial release of Context Graph Python SDK
- Sync and async clients (`ContextGraph`, `AsyncContextGraph`)
- Decision logging API (`cg.decisions.create()`, `cg.decisions.list()`, `cg.decisions.get()`)
- Context addition API (`cg.decisions.add_context()`)
- Human override capture API (`cg.overrides.create()`, `cg.overrides.list()`)
- Semantic search API (`cg.search.semantic()`)
- Text search fallback API (`cg.search.text()`)
- `@cg.decision()` decorator for automatic decision logging
- Pydantic v2 models for type safety
- Comprehensive exception hierarchy
- Context manager support for resource cleanup
- Optional OpenAI embeddings support (`pip install context-graph[embeddings]`)
- Full test suite with 78% coverage

### Documentation
- Comprehensive README with examples
- Inline docstrings for all public APIs
- Example scripts for integration testing

[0.1.0]: https://github.com/garywu/context-graph-python/releases/tag/v0.1.0
