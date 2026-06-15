import { useState } from 'react'
import { useNavigate, useParams } from 'react-router-dom'
import { FiArrowLeft, FiStopCircle, FiXCircle, FiPlusCircle } from 'react-icons/fi'
import Badge from '../components/atoms/Badge'
import Spinner from '../components/atoms/Spinner'
import ErrorMessage from '../components/atoms/ErrorMessage'
import Button from '../components/atoms/Button'
import WorkflowProgressTracker from '../components/organisms/WorkflowProgressTracker'
import ReportView from '../components/organisms/ReportView'
import FollowUpChat from '../components/organisms/FollowUpChat'
import { useSession } from '../hooks/useSessions'
import { cancelSession } from '../api/sessions'

export default function SessionDetailPage() {
  const { id } = useParams<{ id: string }>()
  const navigate = useNavigate()
  const { session, loading, error, refetch } = useSession(id ?? '')
  const [cancelling, setCancelling] = useState(false)
  const [cancelError, setCancelError] = useState<string | null>(null)

  const handleStop = async () => {
    if (!id || cancelling) return
    setCancelling(true)
    setCancelError(null)
    try {
      await cancelSession(id)
      navigate('/')
    } catch {
      setCancelError('Could not stop the session. Please try again.')
      setCancelling(false)
    }
  }

  if (loading) {
    return (
      <div className="min-h-screen bg-secondary flex items-center justify-center">
        <Spinner size="lg" />
      </div>
    )
  }

  if (error || !session) {
    return (
      <div className="min-h-screen bg-secondary flex items-center justify-center px-4">
        <div className="max-w-sm w-full">
          <ErrorMessage
            title="Session not found"
            message="This research session doesn't exist or couldn't be loaded."
            action={
              <Button variant="secondary" onClick={() => navigate('/')}>
                Back to Home
              </Button>
            }
          />
        </div>
      </div>
    )
  }

  const isRunning = session.status === 'running'
  const isCancelled = session.status === 'cancelled'
  const showTracker =
    session.status === 'running' ||
    session.status === 'completed' ||
    session.status === 'failed' ||
    session.status === 'cancelled'

  return (
    <div className="min-h-screen bg-secondary">
      <div className="mx-auto max-w-3xl px-4 py-12 flex flex-col gap-8">
        <div className="flex items-center justify-between">
          <button
            onClick={() => navigate('/')}
            className="flex items-center gap-1.5 text-sm text-gray-500 hover:text-gray-800 transition-colors duration-200 -ml-1"
          >
            <FiArrowLeft className="h-4 w-4" />
            Back
          </button>

          {isRunning && (
            <button
              onClick={handleStop}
              disabled={cancelling}
              className="flex items-center gap-2 rounded-xl border border-red-200 bg-red-50 px-4 py-2 text-sm font-medium text-red-500 hover:bg-red-100 hover:border-red-300 transition-all duration-200 disabled:opacity-60 disabled:cursor-not-allowed"
            >
              {cancelling ? (
                <span className="h-4 w-4 rounded-full border-2 border-red-400 border-t-transparent animate-spin" />
              ) : (
                <FiStopCircle className="h-4 w-4" />
              )}
              {cancelling ? 'Stopping…' : 'Stop Research'}
            </button>
          )}
        </div>

        {cancelError && (
          <p className="text-sm text-red-500 text-center">{cancelError}</p>
        )}

        <div className="flex flex-col gap-3">
          <div className="flex items-start justify-between gap-4 flex-wrap">
            <h1 className="text-2xl font-medium text-gray-900 tracking-tight">
              {session.company_name}
            </h1>
            <Badge status={session.status} />
          </div>
          <a
            href={session.website}
            target="_blank"
            rel="noopener noreferrer"
            className="text-sm text-primary hover:underline"
          >
            {session.website}
          </a>
          <p className="text-sm text-gray-500 leading-relaxed">{session.objective}</p>
        </div>

        {session.status === 'failed' && (
          <ErrorMessage
            title="Research workflow failed"
            message="The AI workflow encountered an error. Partial results may be shown below."
          />
        )}

        {isCancelled && (
          <div className="rounded-2xl border border-gray-200 bg-white px-6 py-8 flex flex-col items-center text-center gap-4">
            <div className="flex h-12 w-12 items-center justify-center rounded-full bg-gray-100">
              <FiXCircle className="h-6 w-6 text-gray-400" />
            </div>
            <div>
              <p className="text-sm font-medium text-gray-700">Research was stopped</p>
              <p className="mt-1 text-sm text-gray-400">
                This session was cancelled before completing. The steps below show how far it got.
              </p>
            </div>
            <button
              onClick={() => navigate('/')}
              className="flex items-center gap-2 rounded-xl bg-primary px-5 py-2.5 text-sm font-medium text-white hover:opacity-90 transition-all duration-200"
            >
              <FiPlusCircle className="h-4 w-4" />
              Start New Research
            </button>
          </div>
        )}

        {showTracker && (
          <WorkflowProgressTracker
            sessionId={session.id}
            isRunning={isRunning}
            onComplete={refetch}
          />
        )}

        {session.report && <ReportView report={session.report} />}

        {session.report && <FollowUpChat sessionId={session.id} />}
      </div>
    </div>
  )
}
