import { useState, useEffect } from 'react'
import { useNavigate } from 'react-router-dom'
import { apiFetch } from '../api/fetch'
import './ProjectsPage.css'

function ProjectsPage() {
    const [studios, setStudios] = useState([])
    const [projects, setProjects] = useState([])
    const [selectedStudio, setSelectedStudio] = useState(null)
    const [showForm, setShowForm] = useState(false)
    const [showStudioForm, setShowStudioForm] = useState(false)
    const [form, setForm] = useState({ name: '', type: 'POSTER', deadline: '' })
    const [studioForm, setStudioForm] = useState({ name: '' })
    const [loading, setLoading] = useState(true)
    const [submitting, setSubmitting] = useState(false)
    const [error, setError] = useState('')
    const navigate = useNavigate()

    useEffect(() => {
        const fetchStudios = async () => {
            try {
                const response = await apiFetch('/studios/')
                if (response.ok) {
                    const data = await response.json()
                    setStudios(data)

                    if (data && data.length > 0) {
                        setSelectedStudio(data[0])
                    } else {
                        setError('No studios found. Please create or join a studio first.')
                    }
                } else {
                    setError('Failed to fetch studios.')
                }
            } catch (err) {
                setError('An error occurred while loading studios.')
            } finally {
                setLoading(false)
            }
        }
        fetchStudios()
    }, [])

    useEffect(() => {
        if (!selectedStudio) return
        const fetchProjects = async () => {
            const response = await apiFetch(`/studios/${selectedStudio.id}/projects/`)
            if (response.ok) {
                const data = await response.json()
                setProjects(data)
            }
        }
        fetchProjects()
    }, [selectedStudio])

    const handleCreate = async (e) => {
        e.preventDefault()

        if (!selectedStudio || !selectedStudio.id) {
            setError('Cannot create a project: No active studio selected.')
            return
        }

        setError('')
        setSubmitting(true)

        try {
            const response = await apiFetch(`/studios/${selectedStudio.id}/projects/`, {
                method: 'POST',
                body: JSON.stringify({
                    name: form.name,
                    type: form.type,
                    ...(form.deadline ? { deadline: form.deadline } : {})
                }),
            })

            if (response.ok) {
                const newProject = await response.json()
                setProjects([...projects, newProject])
                setShowForm(false)
                setForm({ name: '', type: 'POSTER', deadline: '' })
            } else {
                const errData = await response.json().catch(() => ({}))
                setError(errData.detail || 'Failed to create project. Please verify required fields.')
            }
        } catch (err) {
            setError('An unexpected error occurred while creating project.')
        } finally {
            setSubmitting(false)
        }
    }

    const handleCreateStudio = async (e) => {
        e.preventDefault()
        const response = await apiFetch('/studios/', {
            method: 'POST',
            body: JSON.stringify(studioForm),
        })
        if (response.ok) {
            const newStudio = await response.json()
            setStudios([...studios, newStudio])
            setSelectedStudio(newStudio)
            setProjects([])
            setShowStudioForm(false)
            setStudioForm({ name: '' })
        }
    }

    if (loading) return <div className="page-loading">Loading...</div>

    return (
        <div className="page-wrapper">
            <header className="page-header">
                <span className="brand">Creative Studio</span>
                <nav className="nav-links">
                    <a href="/dashboard">Dashboard</a>
                    <a href="/projects" className="active">Projects</a>
                    {selectedStudio && <a href={`/team/${selectedStudio.id}`}>Team</a>}
                </nav>
            </header>

            <main className="page-main">
                {/* Studio selector */}
                {studios.length > 1 && (
                    <div className="studio-tabs">
                        {studios.map(s => (
                            <button
                                key={s.id}
                                className={`studio-tab ${selectedStudio?.id === s.id ? 'active' : ''}`}
                                onClick={() => setSelectedStudio(s)}
                            >
                                {s.name}
                            </button>
                        ))}
                    </div>
                )}

                <div className="section-header">
                    <h2 className="page-title">
                        {selectedStudio ? selectedStudio.name : 'Projects'}
                    </h2>
                    <div className="nav-links">
                        <button className="btn-primary" onClick={() => setShowStudioForm(!showStudioForm)}>
                            {showStudioForm ? 'Cancel' : '+ New Studio'}
                        </button>
                        <button className="btn-primary" onClick={() => setShowForm(!showForm)} disabled={!selectedStudio}>
                            {showForm ? 'Cancel' : '+ New Project'}
                        </button>
                    </div>
                </div>

                {error && <p className="error-message" style={{ color: '#e53e3e', marginBottom: '12px' }}>{error}</p>}

                {showStudioForm && (
                    <form onSubmit={handleCreateStudio} className="inline-form">
                        <input
                            placeholder="Studio name"
                            value={studioForm.name}
                            onChange={e => setStudioForm({ name: e.target.value })}
                            required
                        />
                        <button type="submit" className="btn-primary">Create Studio</button>
                    </form>
                )}

                {/* Create project form */}
                {showForm && selectedStudio && (
                    <form onSubmit={handleCreate} className="inline-form">
                        <input
                            placeholder="Project name"
                            value={form.name}
                            onChange={e => setForm({ ...form, name: e.target.value })}
                            required
                        />
                        <select
                            value={form.type}
                            onChange={e => setForm({ ...form, type: e.target.value })}
                        >
                            <option value="POSTER">Poster</option>
                            <option value="VIDEO">Video</option>
                            <option value="CAMPAIGN">Campaign</option>
                            <option value="CONTENT">Content</option>
                        </select>
                        <input
                            type="date"
                            value={form.deadline}
                            onChange={e => setForm({ ...form, deadline: e.target.value })}
                        />
                        <button type="submit" className="btn-primary" disabled={submitting || !selectedStudio}>
                            {submitting ? 'Creating...' : 'Create'}
                        </button>
                    </form>
                )}

                {/* Projects list */}
                {!selectedStudio ? (
                    <p className="empty">Please select or create a Studio first.</p>
                ) : projects.length === 0 ? (
                    <p className="empty">No projects yet.</p>
                ) : (
                    <div className="projects-list">
                        {projects.map(project => (
                            <div
                                key={project.id}
                                className="project-row"
                                onClick={() => navigate(`/projects/${selectedStudio.id}/${project.id}`)}
                            >
                                <div>
                                    <p className="project-name">{project.name}</p>
                                    <p className="project-sub">{project.type} {project.deadline ? `· Due ${project.deadline}` : ''}</p>
                                </div>
                                <span className={`tag status-${(project.status || 'DRAFT').toLowerCase()}`}>
                                    {project.status || 'DRAFT'}
                                </span>
                            </div>
                        ))}
                    </div>
                )}
            </main>
        </div>
    )
}

export default ProjectsPage
