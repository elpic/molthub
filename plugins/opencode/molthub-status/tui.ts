import { Plugin } from "@opencode/plugin/tui"
import { execFileSync } from "node:child_process"
import fs from "node:fs"
import os from "node:os"
import path from "node:path"

// Every skill in the pack (and in .molthub-local) is a molthub skill. Do not keep a
// hand-maintained list: a new skill was invisible until it was added here.
const PACK = process.env.MOLTHUB_DIR || path.join(os.homedir(), ".molthub")
const LOCAL = path.join(os.homedir(), ".molthub-local", "skills")
const CACHE = process.env.MOLTHUB_CACHE_DIR || path.join(os.homedir(), ".cache", "molthub")
const MEMORY = [
  path.join(os.homedir(), ".config", "opencode", "AGENTS.md"),
  path.join(os.homedir(), ".claude", "CLAUDE.md"),
]

function listSkills(): Set<string> {
  const skills = new Set<string>()
  for (const root of [path.join(PACK, "skills"), LOCAL]) {
    try {
      for (const entry of fs.readdirSync(root, { withFileTypes: true })) {
        if (entry.isDirectory() && entry.name !== "_template") {
          skills.add(entry.name)
        }
      }
    } catch {
      // pack or local store missing
    }
  }
  return skills
}

function version(): string {
  try {
    return execFileSync("git", ["-C", PACK, "describe", "--tags", "--abbrev=0"], {
      encoding: "utf8",
      timeout: 1000,
    }).trim()
  } catch {
    return ""
  }
}

function storeSpec(): string {
  for (const file of MEMORY) {
    try {
      const match = fs.readFileSync(file, "utf8").match(/^STORE:\s*(.+)$/m)
      if (match) return match[1].trim()
    } catch {
      // memory file not present
    }
  }
  return ""
}

function ruleFile(skill: string): string | null {
  const spec = storeSpec()
  if (spec.startsWith("gist ")) {
    const id = spec.split(/\s+/)[1]
    return path.join(CACHE, `gist-${id}`, `rules-${skill}.yml`)
  }
  if (spec.startsWith("file ")) {
    return path.join(spec.slice(5).trim(), `rules-${skill}.yml`)
  }
  return null
}

function counts(skill: string): { active: number; probation: number; updated: string } | null {
  const file = ruleFile(skill)
  if (!file) return null
  try {
    const text = fs.readFileSync(file, "utf8")
    const active = (text.match(/^\s*status:\s*active\b/gm) || []).length
    const probation = (text.match(/^\s*status:\s*probation\b/gm) || []).length
    const updated = (text.match(/^updated:\s*['"]?([0-9-]+)/m) || [])[1] || ""
    return { active, probation, updated }
  } catch {
    return null
  }
}

export default Plugin.define({
  id: "molthub.status.tui",
  setup(context) {
    const tag = version()

    const stop = context.data.on("session.skill.activated", (event) => {
      const skill = String(event.data.id)
      if (!listSkills().has(skill)) return

      const rules = counts(skill)
      const detail = rules
        ? ` — ${rules.active} active, ${rules.probation} probation${rules.updated ? ` · updated ${rules.updated}` : ""}`
        : " · rules loaded"

      context.ui.toast.show({
        title: tag ? `molthub ${tag}` : "molthub",
        message: `Using molthub ${skill}${detail}`,
        variant: "info",
        duration: 3500,
      })
    })

    return () => stop()
  },
})
