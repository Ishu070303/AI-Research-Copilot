import SessionCreateForm from '../components/organisms/SessionCreateForm'
import SessionHistoryList from '../components/organisms/SessionHistoryList'

export default function HomePage() {
  return (
    <div className="min-h-screen bg-secondary">
      <div className="mx-auto max-w-3xl px-4 py-16 flex flex-col gap-12">
        <header className="text-center">
          <h1 className="text-3xl font-medium text-gray-900 tracking-tight">Research Copilot</h1>
          <p className="mt-2 text-base text-gray-500">
            AI-powered company research for better sales conversations.
          </p>
        </header>

        <SessionCreateForm />

        <SessionHistoryList />
      </div>
    </div>
  )
}
