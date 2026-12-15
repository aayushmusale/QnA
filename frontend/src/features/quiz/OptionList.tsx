import { optionLabel } from '../../lib/options'
import { cx } from '../../lib/cx'

interface OptionListProps {
  /** Unique per question so each question gets its own radio group. */
  name: string
  legend: string
  options: string[]
  selected: number | null
  onSelect: (index: number) => void
}

/** Native radio inputs give keyboard and screen-reader behaviour for free. */
export function OptionList({ name, legend, options, selected, onSelect }: OptionListProps) {
  return (
    <fieldset>
      <legend className="sr-only">{legend}</legend>
      <div className="space-y-3">
        {options.map((option, index) => {
          const isSelected = selected === index

          return (
            <label
              key={option}
              className={cx(
                'flex cursor-pointer items-start gap-4 rounded-xl border bg-surface px-4 py-3.5',
                'transition-colors duration-150 has-focus-visible:outline-2',
                'has-focus-visible:outline-offset-2 has-focus-visible:outline-accent',
                isSelected ? 'border-accent' : 'border-line hover:border-line-strong',
              )}
            >
              <input
                type="radio"
                name={name}
                checked={isSelected}
                onChange={() => onSelect(index)}
                className="sr-only"
              />
              <span
                aria-hidden="true"
                className={cx(
                  'mt-0.5 flex size-7 shrink-0 items-center justify-center rounded-full border',
                  'text-sm font-semibold transition-colors duration-150',
                  isSelected
                    ? 'border-accent bg-accent text-white'
                    : 'border-line-strong text-ink-soft',
                )}
              >
                {optionLabel(index)}
              </span>
              <span className="pt-0.5">
                <span className={cx(isSelected && 'marker marker-swipe')}>{option}</span>
              </span>
            </label>
          )
        })}
      </div>
    </fieldset>
  )
}
