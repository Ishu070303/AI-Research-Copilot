import { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import Card from '../atoms/Card'
import Button from '../atoms/Button'
import Input from '../atoms/Input'
import TextArea from '../atoms/TextArea'
import SessionFormField from '../molecules/SessionFormField'
import { createSession, runSession } from '../../api/sessions'

interface FormState {
  company_name: string
  website: string
  objective: string
}

interface Errors {
  company_name?: string
  website?: string
  objective?: string
}

function validate(form: FormState): Errors {
  const errors: Errors = {}
  if (!form.company_name.trim()) errors.company_name = 'Company name is required.'
  if (!form.website.trim()) errors.website = 'Website URL is required.'
  if (!form.objective.trim()) errors.objective = 'Research objective is required.'
  return errors
}

export default function SessionCreateForm() {
  const navigate = useNavigate()
  const [form, setForm] = useState<FormState>({ company_name: '', website: '', objective: '' })
  const [errors, setErrors] = useState<Errors>({})
  const [loading, setLoading] = useState(false)
  const [submitError, setSubmitError] = useState<string | null>(null)

  const handleChange = (field: keyof FormState) => (
    e: React.ChangeEvent<HTMLInputElement | HTMLTextAreaElement>,
  ) => {
    setForm(prev => ({ ...prev, [field]: e.target.value }))
    if (errors[field]) setErrors(prev => ({ ...prev, [field]: undefined }))
  }

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    const errs = validate(form)
    if (Object.keys(errs).length > 0) {
      setErrors(errs)
      return
    }
    setLoading(true)
    setSubmitError(null)
    try {
      const session = await createSession(form)
      await runSession(session.id)
      navigate(`/sessions/${session.id}`)
    } catch {
      setSubmitError('Failed to start research. Please check the backend is running.')
    } finally {
      setLoading(false)
    }
  }

  return (
    <Card>
      <form onSubmit={handleSubmit} className="flex flex-col gap-5" noValidate>
        <SessionFormField label="Company Name" htmlFor="company_name" required>
          <Input
            id="company_name"
            placeholder="e.g. Acme Corp"
            value={form.company_name}
            onChange={handleChange('company_name')}
            error={errors.company_name}
            disabled={loading}
          />
        </SessionFormField>

        <SessionFormField label="Website URL" htmlFor="website" required>
          <Input
            id="website"
            type="url"
            placeholder="https://example.com"
            value={form.website}
            onChange={handleChange('website')}
            error={errors.website}
            disabled={loading}
          />
        </SessionFormField>

        <SessionFormField label="Research Objective" htmlFor="objective" required>
          <TextArea
            id="objective"
            rows={3}
            placeholder="e.g. Understand their go-to-market strategy and identify pain points we can address."
            value={form.objective}
            onChange={handleChange('objective')}
            error={errors.objective}
            disabled={loading}
          />
        </SessionFormField>

        {submitError && (
          <p className="text-sm text-red-500 text-center">{submitError}</p>
        )}

        <Button type="submit" loading={loading} className="w-full">
          Start Research
        </Button>
      </form>
    </Card>
  )
}
