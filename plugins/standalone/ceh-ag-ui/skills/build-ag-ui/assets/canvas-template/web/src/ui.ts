// Shared Tailwind classes on the theme's tokens, shaped like shadcn's nova style (card, button,
// input). Every colour is a token utility, so swapping theme.css re-themes the canvas.
export const card = "flex flex-col gap-3 rounded-xl bg-card p-4 text-sm text-card-foreground ring-1 ring-foreground/10";
export const cardTitle = "text-base font-medium leading-snug";
export const eyebrow = "text-xs font-medium uppercase tracking-wide text-muted-foreground";

const button =
  "inline-flex shrink-0 items-center justify-center gap-1.5 rounded-lg border border-transparent text-sm font-medium whitespace-nowrap outline-none transition-all focus-visible:border-ring focus-visible:ring-3 focus-visible:ring-ring/50 disabled:pointer-events-none disabled:opacity-50";
export const buttonPrimary = `${button} h-8 px-2.5 bg-primary text-primary-foreground hover:bg-primary/80`;
export const buttonOutline = `${button} h-8 px-2.5 border-border bg-background hover:bg-muted dark:border-input dark:bg-input/30`;
export const buttonOutlineSm = buttonOutline.replace("h-8 px-2.5", "h-7 px-2.5 text-[0.8rem]");

export const input =
  "h-8 w-full min-w-0 rounded-lg border border-input bg-transparent px-2.5 py-1 text-sm outline-none placeholder:text-muted-foreground focus-visible:border-ring focus-visible:ring-3 focus-visible:ring-ring/50 dark:bg-input/30";
