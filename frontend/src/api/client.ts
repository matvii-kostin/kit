import type {
  CourseDetail,
  CourseSummary,
  MaterialDetail,
  MaterialStatus,
} from '../types'

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  const res = await fetch(path, {
    headers: {
      Accept: 'application/json',
      'Content-Type': 'application/json',
      ...(init?.headers ?? {}),
    },
    ...init,
  })

  if (!res.ok) {
    const text = await res.text().catch(() => '')
    throw new Error(`API ${res.status}: ${text || res.statusText}`)
  }

  return res.json() as Promise<T>
}

export function fetchCourses(): Promise<CourseSummary[]> {
  return request('/api/courses')
}

export function fetchCourse(courseId: string): Promise<CourseDetail> {
  return request(`/api/courses/${encodeURIComponent(courseId)}`)
}

export function fetchMaterial(materialId: string): Promise<MaterialDetail> {
  return request(`/api/materials/${encodeURIComponent(materialId)}`)
}

export function updateMaterialStatus(
  materialId: string,
  status: MaterialStatus,
): Promise<{ id: string; status: MaterialStatus }> {
  return request(`/api/materials/${encodeURIComponent(materialId)}/status`, {
    method: 'PATCH',
    body: JSON.stringify({ status }),
  })
}
