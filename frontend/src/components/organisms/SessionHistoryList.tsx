import SessionListItem from '../molecules/SessionListItem'
import { useSessionList } from '../../hooks/useSessions'
import Button from '../atoms/Button'

function SkeletonRow() {
  return (
    <div className="rounded-2xl bg-white border border-gray-100 px-5 py-4 flex items-center justify-between gap-4 animate-pulse">
      <div className="flex-1 space-y-2">
        <div className="h-3.5 bg-gray-200 rounded w-2/5" />
        <div className="h-3 bg-gray-100 rounded w-1/4" />
      </div>
      <div className="flex gap-3 items-center">
        <div className="h-5 w-16 bg-gray-100 rounded-full" />
        <div className="h-3 w-14 bg-gray-100 rounded" />
      </div>
    </div>
  )
}

export default function SessionHistoryList() {
  const { sessions, loading, error, refetch } = useSessionList()

  return (
    <section>
      <h2 className="text-base font-medium text-gray-700 mb-4">Recent Sessions</h2>

      {loading && (
        <div className="flex flex-col gap-3">
          {[1, 2, 3].map(i => <SkeletonRow key={i} />)}
        </div>
      )}

      {error && (
        <div className="rounded-2xl border border-red-100 bg-red-50 p-5 text-center">
          <p className="text-sm text-red-500 mb-3">{error}</p>
          <Button variant="secondary" onClick={refetch}>Retry</Button>
        </div>
      )}

      {!loading && !error && sessions.length === 0 && (
        <div className="rounded-2xl border border-dashed border-gray-200 p-8 text-center">
          <p className="text-sm text-gray-500">
            No research sessions yet — create your first one above.
          </p>
        </div>
      )}

      {!loading && !error && sessions.length > 0 && (
        <div className="flex flex-col gap-3">
          {sessions.map(session => (
            <SessionListItem key={session.id} session={session} />
          ))}
        </div>
      )}
    </section>
  )
}
