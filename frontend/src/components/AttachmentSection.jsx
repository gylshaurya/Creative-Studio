import { useState, useEffect } from 'react'
import { apiFetch } from '../api/fetch'

function AttachmentSection({ studioId, projectId, taskId }) {
    const [attachments, setAttachments] = useState([])
    const [title, setTitle] = useState('')
    const [file, setFile] = useState(null)
    const [uploading, setUploading] = useState(false)
    const [error, setError] = useState('')

    const fetchAttachments = async () => {
        try {
            const res = await apiFetch(`/studios/${studioId}/projects/${projectId}/tasks/${taskId}/attachments/`)
            if (res.ok) {
                const data = await res.json()
                setAttachments(data)
            }
        } catch (err) {
            console.error('Failed to load attachments', err)
        }
    }

    useEffect(() => {
        if (taskId) fetchAttachments()
    }, [taskId])

    const handleUpload = async (e) => {
        e.preventDefault()
        if (!file) {
            setError('Please select a file to upload.')
            return
        }

        setUploading(true)
        setError('')

        const formData = new FormData()
        formData.append('title', title || file.name)
        formData.append('file', file)

        try {
            const res = await apiFetch(
                `/studios/${studioId}/projects/${projectId}/tasks/${taskId}/attachments/`,
                {
                    method: 'POST',
                    body: formData,
                }
            )

            if (res.ok) {
                setTitle('')
                setFile(null)
                e.target.reset()
                fetchAttachments()
            } else {
                const data = await res.json()
                setError(data.detail || 'Failed to upload attachment.')
            }
        } catch (err) {
            setError('An unexpected error occurred.')
        } finally {
            setUploading(false)
        }
    }

    const handleDelete = async (attachmentId) => {
        try {
            const res = await apiFetch(
                `/studios/${studioId}/projects/${projectId}/tasks/${taskId}/attachments/${attachmentId}/`,
                { method: 'DELETE' }
            )
            if (res.ok) {
                fetchAttachments()
            }
        } catch (err) {
            console.error('Failed to delete attachment', err)
        }
    }

    return (
        <div className="modal-section attachment-section">
            <p className="modal-section-title">Attachments</p>

            {/* List existing attachments */}
            {attachments.length === 0 ? (
                <p className="empty">No attachments yet.</p>
            ) : (
                <ul className="attachment-list" style={{ listStyle: 'none', padding: 0 }}>
                    {attachments.map((att) => (
                        <li key={att.id} className="attachment-item" style={{ display: 'flex', justifyContent: 'space-between', marginBottom: '8px' }}>
                            <a href={att.file_url || att.file} target="_blank" rel="noopener noreferrer">
                                📎 {att.title || 'Attachment'}
                            </a>
                            <button type="button" className="btn-secondary" onClick={() => handleDelete(att.id)}>
                                Delete
                            </button>
                        </li>
                    ))}
                </ul>
            )}

            {/* Upload Form */}
            <form onSubmit={handleUpload} className="attachment-form" style={{ marginTop: '12px', display: 'flex', flexDirection: 'column', gap: '8px' }}>
                {error && <p className="error-message" style={{ color: 'red', fontSize: '0.85rem' }}>{error}</p>}
                
                <input
                    type="text"
                    placeholder="Attachment Title (optional)"
                    value={title}
                    onChange={(e) => setTitle(e.target.value)}
                />
                
                <input
                    type="file"
                    onChange={(e) => setFile(e.target.files[0])}
                    required
                />
                
                <button type="submit" className="btn-primary" disabled={uploading}>
                    {uploading ? 'Uploading...' : 'Upload File'}
                </button>
            </form>
        </div>
    )
}

export default AttachmentSection