import { useState } from 'react'
import ReactMarkdown from 'react-markdown'
import remarkGfm from 'remark-gfm'
import { FiChevronDown, FiChevronUp } from 'react-icons/fi'

interface ReportSectionProps {
  title: string
  content: string | string[]
  isSources?: boolean
  defaultOpen?: boolean
}

function MarkdownContent({ text }: { text: string }) {
  return (
    <ReactMarkdown
      remarkPlugins={[remarkGfm]}
      components={{
        p: ({ children }) => (
          <p className="text-sm text-gray-700 leading-relaxed mb-3 last:mb-0">{children}</p>
        ),
        strong: ({ children }) => (
          <strong className="font-semibold text-gray-900">{children}</strong>
        ),
        em: ({ children }) => <em className="italic text-gray-700">{children}</em>,
        ol: ({ children }) => (
          <ol className="list-none space-y-3 text-sm text-gray-700">{children}</ol>
        ),
        ul: ({ children }) => (
          <ul className="space-y-2 text-sm text-gray-700">{children}</ul>
        ),
        li: ({ children }) => (
          <li className="flex gap-2 leading-relaxed">
            <span className="text-primary mt-0.5 shrink-0 font-medium">•</span>
            <span>{children}</span>
          </li>
        ),
        h1: ({ children }) => (
          <h1 className="text-base font-semibold text-gray-900 mb-2">{children}</h1>
        ),
        h2: ({ children }) => (
          <h2 className="text-sm font-semibold text-gray-800 mb-1">{children}</h2>
        ),
        a: ({ href, children }) => (
          <a
            href={href}
            target="_blank"
            rel="noopener noreferrer"
            className="text-primary hover:underline break-all"
          >
            {children}
          </a>
        ),
      }}
    >
      {text}
    </ReactMarkdown>
  )
}

export default function ReportSection({
  title,
  content,
  isSources = false,
  defaultOpen = true,
}: ReportSectionProps) {
  const [open, setOpen] = useState(defaultOpen)

  return (
    <div className="rounded-2xl bg-secondary border border-gray-100 overflow-hidden">
      <button
        onClick={() => setOpen(o => !o)}
        className="w-full flex items-center justify-between px-6 py-4 text-left hover:bg-amber-50 transition-colors duration-150"
      >
        <span className="text-sm font-semibold text-gray-800">{title}</span>
        {open ? (
          <FiChevronUp className="h-4 w-4 text-gray-400 shrink-0 ml-4" />
        ) : (
          <FiChevronDown className="h-4 w-4 text-gray-400 shrink-0 ml-4" />
        )}
      </button>

      {open && (
        <div className="px-6 pb-5 pt-1">
          {Array.isArray(content) ? (
            <ul className="space-y-2">
              {content.map((item, i) =>
                isSources ? (
                  <li key={i} className="text-sm flex gap-2">
                    <span className="text-primary mt-0.5 shrink-0">•</span>
                    {item.startsWith('http://') || item.startsWith('https://') ? (
                      <a
                        href={item}
                        target="_blank"
                        rel="noopener noreferrer"
                        className="text-primary hover:underline break-all"
                      >
                        {item}
                      </a>
                    ) : (
                      <span className="text-gray-500 break-all">{item}</span>
                    )}
                  </li>
                ) : (
                  <li key={i} className="flex gap-2 text-sm text-gray-700">
                    <span className="text-primary mt-0.5 shrink-0">•</span>
                    <span className="leading-relaxed">{item}</span>
                  </li>
                ),
              )}
            </ul>
          ) : (
            <MarkdownContent text={content} />
          )}
        </div>
      )}
    </div>
  )
}
