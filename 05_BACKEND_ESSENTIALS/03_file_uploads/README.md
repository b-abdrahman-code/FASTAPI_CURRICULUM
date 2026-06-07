# File Uploads

FastAPI handles file uploads with `File` and `UploadFile`.

## Key Concepts
- `UploadFile`: async file object with metadata (filename, content_type)
- `File(...)`: marks a field as a file upload
- Files are uploaded as `multipart/form-data`
- Validate file type and size before processing

## Best Practices
- Always check file type (don't trust the filename extension)
- Set a max file size
- Store files outside the web root (or use cloud storage like S3)
- Return a URL or ID, not the raw file content
