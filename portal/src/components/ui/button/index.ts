import type { VariantProps } from 'class-variance-authority'
import { cva } from 'class-variance-authority'

export { default as Button } from './Button.vue'

export const buttonVariants = cva(
  'focus-visible:border-ring focus-visible:ring-ring/50 aria-invalid:ring-destructive/20 dark:aria-invalid:ring-destructive/40 aria-invalid:border-destructive dark:aria-invalid:border-destructive/50 rounded-lg border border-transparent bg-clip-padding text-sm font-medium focus-visible:ring-3 aria-invalid:ring-3 active:not-aria-[haspopup]:translate-y-px [&_svg:not([class*=size-])]:size-4 group/button inline-flex shrink-0 items-center justify-center whitespace-nowrap transition-all outline-none select-none disabled:pointer-events-none disabled:opacity-50 [&_svg]:pointer-events-none [&_svg]:shrink-0',
  {
    variants: {
      variant: {
        default: 'bg-[var(--color-pizarra)]/40 hover:bg-[var(--color-pizarra)]/60 text-gray-100 dark:bg-[var(--color-pizarra)]/60 dark:hover:bg-[var(--color-pizarra)]/80 ',
        blue: 'bg-[var(--color-navbar)]/80 hover:bg-[var(--color-navbar)] text-gray-100 dark:bg-[var(--color-pizarra)] dark:hover:bg-[var(--color-pizarra)]/40 ',
        red: 'bg-[#b42318]/80 text-gray-100 hover:bg-[#b42318] dark:bg-[#b42318] dark:hover:bg-[#b42318]/70',
        verde: 'bg-[var(--color-success)] text-gray-100 hover:bg-[var(--color-success)]/80 dark:bg-[var(--color-success)]/40 dark:hover:bg-[var(--color-success)]/70',
        desayuno: 'bg-[#f4ddab] text-[#49391d] dark:bg-[#765a31] dark:text-[#fff7e5] hover:brightness-85',
        almuerzo: 'bg-[#b9ddd0] text-[#183d32] dark:bg-[#376d58] dark:text-[#eefbf4] hover:brightness-85',
        merienda: 'bg-[#e6c9d9] text-[#4b293b] dark:bg-[#784d64] dark:text-[#fff1f7] hover:brightness-85',
        cena: 'bg-[#c9d4e8] text-[#283954] dark:bg-[#4c6283] dark:text-[#f1f5ff] hover:brightness-85',
        create: 'border-2 border-[var(--color-navbar)] bg-[var(--color-navbar)]/5 font-extrabold text-[var(--color-pino)] hover:bg-[var(--color-success)]/20 dark:border-[var(--color-menta)] dark:bg-[var(--color-navbar)] dark:text-[var(--color-menta)] dark:hover:bg-[var(--color-niebla-menta)]',
        outline: 'border-border bg-background text-foreground hover:bg-muted hover:text-foreground dark:bg-input/30 dark:border-input dark:hover:bg-input/50 aria-expanded:bg-muted aria-expanded:text-foreground',
        secondary: 'bg-secondary text-secondary-foreground hover:bg-secondary/80 aria-expanded:bg-secondary aria-expanded:text-secondary-foreground',
        ghost: 'hover:bg-muted hover:text-foreground dark:hover:bg-muted/50 aria-expanded:bg-muted aria-expanded:text-foreground',
        destructive: 'bg-destructive/10 hover:bg-destructive/20 focus-visible:ring-destructive/20 dark:focus-visible:ring-destructive/40 dark:bg-destructive/20 text-destructive focus-visible:border-destructive/40 dark:hover:bg-destructive/30',
        link: 'text-primary underline-offset-4 hover:underline',
      },
      size: {
        'default': 'h-8 gap-1.5 px-2.5 has-data-[icon=inline-end]:pr-2 has-data-[icon=inline-start]:pl-2',
        'xs': 'h-6 gap-1 rounded-[min(var(--radius-md),10px)] px-2 text-xs in-data-[slot=button-group]:rounded-lg has-data-[icon=inline-end]:pr-1.5 has-data-[icon=inline-start]:pl-1.5 [&_svg:not([class*=size-])]:size-3',
        'sm': 'h-7 gap-1 rounded-[min(var(--radius-md),12px)] px-2.5 text-[0.8rem] in-data-[slot=button-group]:rounded-lg has-data-[icon=inline-end]:pr-1.5 has-data-[icon=inline-start]:pl-1.5 [&_svg:not([class*=size-])]:size-3.5',
        'lg': 'h-9 gap-1.5 px-2.5 has-data-[icon=inline-end]:pr-2 has-data-[icon=inline-start]:pl-2',
        touch: 'h-12 gap-1.5 px-4 has-data-[icon=inline-end]:pr-3 has-data-[icon=inline-start]:pl-3',
        'icon': 'size-8',
        'icon-xs': 'size-6 rounded-[min(var(--radius-md),10px)] in-data-[slot=button-group]:rounded-lg [&_svg:not([class*=size-])]:size-3',
        'icon-sm': 'size-7 rounded-[min(var(--radius-md),12px)] in-data-[slot=button-group]:rounded-lg',
        'icon-lg': 'size-9',
      },
    },
    defaultVariants: {
      variant: 'default',
      size: 'default',
    },
  },
)
export type ButtonVariants = VariantProps<typeof buttonVariants>
