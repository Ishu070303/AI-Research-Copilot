import type { ReportSections } from '../../types/session'
import ReportSection from '../molecules/ReportSection'
import { REPORT_SECTION_LABELS } from '../../utils/formatters'

interface ReportViewProps {
  report: ReportSections
}

const STRING_SECTIONS: (keyof ReportSections)[] = [
  'company_overview',
  'products_and_services',
  'target_customers',
  'business_signals',
  'risks_and_challenges',
  'suggested_outreach_strategy',
]

const LIST_SECTIONS: (keyof ReportSections)[] = [
  'suggested_discovery_questions',
  'unknowns',
]

export default function ReportView({ report }: ReportViewProps) {
  return (
    <section>
      <h2 className="text-base font-medium text-gray-700 mb-4">Research Report</h2>
      <div className="flex flex-col gap-3">
        {STRING_SECTIONS.map(key => (
          <ReportSection
            key={key}
            title={REPORT_SECTION_LABELS[key]}
            content={report[key] as string}
          />
        ))}
        {LIST_SECTIONS.map(key => (
          <ReportSection
            key={key}
            title={REPORT_SECTION_LABELS[key]}
            content={report[key] as string[]}
          />
        ))}
        <ReportSection
          title={REPORT_SECTION_LABELS['sources']}
          content={report.sources}
          isSources
        />
      </div>
    </section>
  )
}
