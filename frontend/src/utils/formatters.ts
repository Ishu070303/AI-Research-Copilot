import { format, formatDistanceToNow } from 'date-fns'

function parseDate(dateStr: string): Date {
  // FastAPI returns UTC timestamps without a 'Z' suffix (e.g. "2024-01-15T10:30:00.123456").
  const normalized =
    dateStr.endsWith('Z') || /[+-]\d{2}:\d{2}$/.test(dateStr) ? dateStr : dateStr + 'Z'
  return new Date(normalized)
}

export function relativeTime(dateStr: string): string {
  return formatDistanceToNow(parseDate(dateStr), { addSuffix: true })
}

export function exactTime(dateStr: string): string {
  return format(parseDate(dateStr), 'MMM d, yyyy · h:mm a')
}

export const STEP_LABELS: Record<string, string> = {
  planner: 'Planning',
  researcher: 'Researching',
  analyzer: 'Analyzing',
  quality_check: 'Quality Check',
  report_generator: 'Generating Report',
}

export const REPORT_SECTION_LABELS: Record<string, string> = {
  company_overview: 'Company Overview',
  products_and_services: 'Products & Services',
  target_customers: 'Target Customers',
  business_signals: 'Business Signals',
  risks_and_challenges: 'Risks & Challenges',
  suggested_discovery_questions: 'Suggested Discovery Questions',
  suggested_outreach_strategy: 'Suggested Outreach Strategy',
  unknowns: 'Unknowns',
  sources: 'Sources',
}
