import { useEffect, useState, useCallback } from "react";
import { toast } from "sonner";

import { useAuth } from "@/providers/AuthProvider";
import { engineApi, type EngineConfig, type EngineSchema, type FieldRule } from "@/services/engine";

import { PageHeader } from "@/components/common/PageHeader";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { Button } from "@/components/ui/button";
import { Slider } from "@/components/ui/slider";
import { Switch } from "@/components/ui/switch";
import { Label } from "@/components/ui/label";
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from "@/components/ui/select";
import { Badge } from "@/components/ui/badge";

function cloneConfig(cfg: EngineConfig): EngineConfig {
  return JSON.parse(JSON.stringify(cfg));
}

function isNumber(v: unknown): v is number {
  return typeof v === "number" && !Number.isNaN(v);
}

// ─── Object (JSON) field editor ──────────────────────────────────────────────

function JsonField({
  value,
  version,
  onChange,
}: {
  value: any;
  version: number;
  onChange: (parsed: any) => void;
}) {
  const [text, setText] = useState("");
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    setText(JSON.stringify(value, null, 2));
    setError(null);
  }, [value, version]);

  function handleChange(next: string) {
    setText(next);
    try {
      const parsed = JSON.parse(next);
      setError(null);
      onChange(parsed);
    } catch (e) {
      setError("Invalid JSON");
    }
  }

  return (
    <div className="space-y-1">
      <textarea
        className="w-full min-h-[120px] rounded-md border bg-transparent px-3 py-2 font-mono text-xs"
        value={text}
        onChange={(e) => handleChange(e.target.value)}
        spellCheck={false}
      />
      {error && <p className="text-xs text-destructive">{error}</p>}
    </div>
  );
}

// ─── Single field editor (schema-driven) ────────────────────────────────────

function FieldEditor({
  rule,
  value,
  version,
  onChange,
}: {
  rule: FieldRule;
  value: any;
  version: number;
  onChange: (v: any) => void;
}) {
  const hasRange = isNumber(rule.min) && isNumber(rule.max);

  if (rule.type === "bool") {
    return (
      <Switch checked={Boolean(value)} onCheckedChange={onChange} />
    );
  }

  if (rule.type === "string" && rule.enum) {
    return (
      <Select value={String(value ?? "")} onValueChange={onChange}>
        <SelectTrigger>
          <SelectValue />
        </SelectTrigger>
        <SelectContent>
          {rule.enum.map((opt) => (
            <SelectItem key={opt} value={opt}>
              {opt}
            </SelectItem>
          ))}
        </SelectContent>
      </Select>
    );
  }

  if (rule.type === "number" || rule.type === "int") {
    const step = rule.type === "int" ? 1 : 0.01;
    if (hasRange) {
      return (
        <div className="space-y-1">
          <Slider
            min={rule.min!}
            max={rule.max!}
            step={step}
            value={[isNumber(value) ? value : rule.min!]}
            onValueChange={([v]) => onChange(v)}
          />
          <p className="text-xs text-muted-foreground">
            Current: {isNumber(value) ? value : "—"} (range {rule.min}–{rule.max})
          </p>
        </div>
      );
    }
    return (
      <Input
        type="number"
        step={step}
        value={isNumber(value) ? value : ""}
        placeholder={value === null ? "null" : ""}
        onChange={(e) => onChange(e.target.value === "" ? null : Number(e.target.value))}
      />
    );
  }

  if (rule.type === "object") {
    return <JsonField value={value} version={version} onChange={onChange} />;
  }

  return (
    <Input value={String(value ?? "")} onChange={(e) => onChange(e.target.value)} />
  );
}

// ─── Section card ────────────────────────────────────────────────────────────

function SectionCard({
  section,
  fields,
  config,
  draft,
  version,
  saving,
  error,
  onFieldChange,
  onSave,
}: {
  section: string;
  fields: Record<string, FieldRule>;
  config: Record<string, any>;
  draft: Record<string, any>;
  version: number;
  saving: boolean;
  error: string | null;
  onFieldChange: (field: string, value: any) => void;
  onSave: () => void;
}) {
  const dirty = JSON.stringify(config) !== JSON.stringify(draft);

  return (
    <Card>
      <CardHeader className="pb-3 flex flex-row items-start justify-between">
        <div>
          <CardTitle className="text-base capitalize">{section}</CardTitle>
          <CardDescription className="text-xs">
            Live-tuned on the running engine
          </CardDescription>
        </div>
        <div className="flex items-center gap-2">
          {dirty && <Badge variant="secondary">unsaved</Badge>}
          <Button size="sm" disabled={saving || !dirty} onClick={onSave}>
            {saving ? "Saving…" : "Save"}
          </Button>
        </div>
      </CardHeader>
      <CardContent className="space-y-4">
        {Object.entries(fields).map(([field, rule]) => (
          <div key={field} className="grid gap-1.5">
            <Label className="text-sm capitalize">
              {field.replace(/_/g, " ")}
            </Label>
            <FieldEditor
              rule={rule}
              value={draft[field]}
              version={version}
              onChange={(v) => onFieldChange(field, v)}
            />
            {error && <p className="text-xs text-destructive">{error}</p>}
          </div>
        ))}
      </CardContent>
    </Card>
  );
}

// ─── Page ────────────────────────────────────────────────────────────────────

export default function SettingsPage() {
  const { user } = useAuth();
  const isAdmin = user?.role === "admin";

  const [schema, setSchema] = useState<EngineSchema | null>(null);
  const [config, setConfig] = useState<EngineConfig | null>(null);
  const [draft, setDraft] = useState<EngineConfig | null>(null);
  const [version, setVersion] = useState(0);
  const [loading, setLoading] = useState(true);
  const [loadError, setLoadError] = useState<string | null>(null);
  const [saving, setSaving] = useState<string | null>(null);
  const [saveErrors, setSaveErrors] = useState<Record<string, string>>({});

  const load = useCallback(async () => {
    setLoading(true);
    setLoadError(null);
    try {
      const [cfg, sch] = await Promise.all([
        engineApi.getConfig(),
        engineApi.getSchema(),
      ]);
      setConfig(cfg);
      setDraft(cloneConfig(cfg));
      setSchema(sch);
      setVersion((v) => v + 1);
    } catch (e: any) {
      setLoadError(e.message ?? "Failed to load engine configuration");
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    load();
  }, [load]);

  function handleFieldChange(section: string, field: string, value: any) {
    setDraft((prev) => {
      if (!prev) return prev;
      return { ...prev, [section]: { ...prev[section], [field]: value } };
    });
    setSaveErrors((prev) => ({ ...prev, [section]: "" }));
  }

  async function handleSave(section: string) {
    if (!draft) return;
    setSaving(section);
    setSaveErrors((prev) => ({ ...prev, [section]: "" }));
    try {
      await engineApi.updateConfig(section, draft[section]);
      setConfig((prev) => (prev ? { ...prev, [section]: cloneConfig(draft)[section] } : prev));
      setVersion((v) => v + 1);
      toast.success(`"${section}" updated — applied live to the engine`);
    } catch (e: any) {
      setSaveErrors((prev) => ({ ...prev, [section]: e.message }));
      toast.error(`Failed to save "${section}": ${e.message}`);
    } finally {
      setSaving(null);
    }
  }

  return (
    <div className="p-6 space-y-6 max-w-4xl mx-auto">
      <PageHeader
        title="Engine Settings"
        description="Tune the detection pipeline live. Changes persist to the engine config and apply immediately."
      />

      {!isAdmin && (
        <div className="rounded-lg border border-amber-500/50 bg-amber-500/10 p-3 text-sm text-amber-600">
          Saving requires <strong>admin</strong> privileges. You can view the current
          configuration, but changes will be rejected by the server.
        </div>
      )}

      <div className="flex justify-end">
        <Button variant="outline" size="sm" onClick={load} disabled={loading}>
          {loading ? "Loading…" : "Reload from Engine"}
        </Button>
      </div>

      {loading && <p className="text-sm text-muted-foreground">Loading configuration…</p>}
      {loadError && (
        <p className="text-sm text-destructive">Error: {loadError}</p>
      )}

      {schema && draft && config && (
        <div className="space-y-6">
          {Object.entries(schema).map(([section, fields]) => (
            <SectionCard
              key={section}
              section={section}
              fields={fields}
              config={config[section]}
              draft={draft[section]}
              version={version}
              saving={saving === section}
              error={saveErrors[section] ?? null}
              onFieldChange={(field, value) => handleFieldChange(section, field, value)}
              onSave={() => handleSave(section)}
            />
          ))}
        </div>
      )}
    </div>
  );
}
