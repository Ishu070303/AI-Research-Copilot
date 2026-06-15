import { useNavigate } from 'react-router-dom'
import Badge from '../atoms/Badge'
import type { SessionResponse } from '../../types/session'
import { exactTime, relativeTime } from '../../utils/formatters'

interface SessionListItemProps {
  session: SessionResponse
}

export default function SessionListItem({ session }: SessionListItemProps) {
  const navigate = useNavigate()

  return (
    <button
      onClick={() => navigate(`/sessions/${session.id}`)}
      className="w-full text-left rounded-2xl bg-white border border-gray-100 shadow-sm px-5 py-4 flex items-center justify-between gap-4 hover:shadow-md hover:bg-gray-50 transition-all duration-200"
    >
      <div className="min-w-0">
        <p className="text-sm font-medium text-gray-800 truncate">{session.company_name}</p>
        <p className="mt-0.5 text-xs text-gray-400 truncate">{session.website}</p>
      </div>
      <div className="flex items-center gap-3 shrink-0">
        <Badge status={session.status} />
        <span
          className="text-xs text-gray-400 whitespace-nowrap"
          title={relativeTime(session.created_at)}
        >
          {exactTime(session.created_at)}
        </span>
      </div>
    </button>
  )
}
