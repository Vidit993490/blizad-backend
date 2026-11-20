// Smoke page: mounts every catalog component with a schema-valid fixture (api/tools/gen_smoke_fixtures.py).
// Each mount sits in its own error boundary so one broken component cannot hide the others.
// Results are published on window.__smoke for tools/smoke_all.mjs.
import "@fontsource-variable/space-grotesk";
import "@fontsource-variable/inter";
import "@fontsource-variable/jetbrains-mono";
import "@/styles/fonts.css";
import "@/styles/globals.css";
import { Component, type ReactNode } from "react";
import { createRoot } from "react-dom/client";
import { MotionConfig } from "framer-motion";
import { registry } from "@/components/sections/registry";
import catalogV2 from "@/lib/catalog-v2.json";
import fixtures from "./fixtures.json";

// v2 layouts reuse a v1 content schema, so they mount with that schema's fixture.
const fixtureKey = (id: string) => (catalogV2 as Record<string, { schema?: string }>)[id]?.schema ?? id;

type Result = { ok: boolean; error?: string };
const results: Record<string, Result> = {};
(window as unknown as { __smoke: Record<string, Result> }).__smoke = results;

class Boundary extends Component<{ id: string; children: ReactNode }, { error: string | null }> {
  state = { error: null as string | null };
  static getDerivedStateFromError(e: Error) { return { error: String(e?.message ?? e) }; }
  componentDidCatch(e: Error) { results[this.props.id] = { ok: false, error: String(e?.message ?? e) }; }
  componentDidMount() { results[this.props.id] ??= { ok: true }; }
  render() {
    return this.state.error
      ? <pre style={{ color: "red", padding: 12 }}>{this.props.id}: {this.state.error}</pre>
      : this.props.children;
  }
}

const entries = Object.entries(registry) as [string, (p: { content: unknown }) => ReactNode][];

createRoot(document.getElementById("root")!).render(
  <MotionConfig reducedMotion="user">
    {entries.map(([id, C]) => (
      // translateZ(0) makes position:fixed navs relative to their own wrapper, so all 8 can coexist.
      <section key={id} data-smoke={id} style={{ transform: "translateZ(0)", minHeight: id.startsWith("NAV") ? 140 : undefined }}>
        <Boundary id={id}><C content={(fixtures as Record<string, unknown>)[fixtureKey(id)]} /></Boundary>
      </section>
    ))}
  </MotionConfig>,
);
