# Changelog

## Unreleased

- Add sync and async image origin management, transformed URLs, jobs, presets, and usage reporting.
- Wait for very large uploads that are still processing when confirmed. `confirm()`, `upload()`, and `resume()` accept `confirm_timeout` and raise `UploadProcessingError` if processing outlasts it.

## 0.1.0 - 2026-10-03

- Initial Python SDK with upload, multipart resume, browser upload preparation, asset management, and delivery URL operations.
- Export response type hints and test retry, cancellation, and signed upload boundaries.
- Add `AsyncPortabyte` with async HTTP requests, async file uploads, and awaited multipart state callbacks.
- Format source and tests with Ruff and enforce formatting in CI.
