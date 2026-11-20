import type { AnchorHTMLAttributes } from "react";

/** Stand-in for next/link. Hrefs are validated at render time (render/page.js), not here. */
export default function Link({ href, ...rest }: AnchorHTMLAttributes<HTMLAnchorElement> & { href: string }) {
  return <a href={href} {...rest} />;
}
