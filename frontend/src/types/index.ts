export type MaterialType =
  | 'ubungsblatt'
  | 'vorlesung'
  | 'ubung'
  | 'tutorium'

export type MaterialStatus = 'todo' | 'in_progress' | 'done'

export interface PrerequisiteRef {
  material_id: string
  title: string
  material_type: MaterialType
  slide_hint: string | null
  task_hint: string | null
}

export interface MaterialSummary {
  id: string
  course_id: string
  title: string
  material_type: MaterialType
  number: number
  status: MaterialStatus
  pdf_url: string | null
}

export interface MaterialDetail extends MaterialSummary {
  summary: string[]
  prerequisites: PrerequisiteRef[]
  pages: number
}

export interface CourseSummary {
  id: string
  code: string
  title: string
  color: string
  total_ubungsblaetter: number
  done_ubungsblaetter: number
  progress: number
}

export interface CourseDetail {
  id: string
  code: string
  title: string
  color: string
  materials: Record<MaterialType, MaterialSummary[]>
}

export const TAB_LABELS: Record<MaterialType, string> = {
  ubungsblatt: 'Übungsblatt',
  vorlesung: 'Vorlesung',
  ubung: 'Übung',
  tutorium: 'Tutorium',
}

export const TABS: MaterialType[] = [
  'ubungsblatt',
  'vorlesung',
  'ubung',
  'tutorium',
]

export const STATUS_LABELS: Record<MaterialStatus, string> = {
  todo: 'To do',
  in_progress: 'In Arbeit',
  done: 'Erledigt',
}
