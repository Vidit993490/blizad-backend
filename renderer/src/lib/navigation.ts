/** Stand-in for next/navigation. A static site has no router; the pathname is the document's. */
export function usePathname(): string {
  return typeof window === "undefined" ? "/" : window.location.pathname;
}
