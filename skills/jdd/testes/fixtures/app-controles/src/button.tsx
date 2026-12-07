import type { ButtonHTMLAttributes } from 'react'

/* Botão base. Todo `<button>` do app passa por aqui. */
export function Button(props: ButtonHTMLAttributes<HTMLButtonElement>) {
  return <button className="btn" {...props} />
}
