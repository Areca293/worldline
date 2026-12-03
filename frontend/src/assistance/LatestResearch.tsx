import { useQuery } from '@tanstack/react-query'
import { Link } from 'react-router-dom'
import { useSession } from '../account/session'
import { get } from '../lib/http'
import { safeExternalUrl, timestampLabel } from '../lib/presentation'
import type { ResearchShelf } from './types'

export function LatestResearch() {
  const session = useSession()
  const userId = session.data?.user?.id
  const latest = useQuery({
    queryKey: ['latest-research', userId],
    queryFn: ({ signal }) => get<ResearchShelf>('ai/research/latest/', signal),
    enabled: userId !== undefined,
  })

  if (userId === undefined || !latest.data?.sources?.length) return null

  return (
    <section
      className="latest-research"
      aria-labelledby="latest-research-title"
    >
      <div className="section-heading">
        <h2 id="latest-research-title">Latest web research</h2>
        <Link className="text-link" to="/research">
          Start a new search
        </Link>
      </div>
      <p className="assistance-meta">
        Sources from your latest web search.
        {latest.data.retrieved_at &&
          ` Retrieved ${timestampLabel(latest.data.retrieved_at)}.`}
      </p>
      <ul>
        {latest.data.sources.map((source) => (
          <li key={source.url}>
            <a
              href={safeExternalUrl(source.url)}
              target="_blank"
              rel="noopener noreferrer"
            >
              {source.title} <span aria-hidden="true">↗</span>
            </a>
            <p className="assistance-meta">
              {source.publisher}
              {source.published_at &&
                ` · Published ${timestampLabel(source.published_at)}`}
            </p>
          </li>
        ))}
      </ul>
    </section>
  )
}
