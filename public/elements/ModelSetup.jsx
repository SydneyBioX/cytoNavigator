import React, { useState } from "react";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";

const DEFAULT_MODELS = { google: "gemini-2.5-flash", openai: "gpt-4.1-mini" };

export default function ModelSetup() {
  const presets = props.presets || [];
  const [provider, setProvider] = useState(props.provider || "google");
  const [model, setModel] = useState(props.model || "gemini-2.5-flash");
  const [preset, setPreset] = useState(presets.length ? presets[0].id : "");
  const [apiKey, setApiKey] = useState("");
  const isLocal = provider === "local";
  const selected = presets.find((item) => item.id === preset);
  const showKey = !isLocal || Boolean(selected && selected.needs_key);

  const chooseProvider = (value) => {
    setProvider(value);
    if (value !== "local") setModel(DEFAULT_MODELS[value]);
  };

  const ready = isLocal
    ? Boolean(preset) && (!showKey || Boolean(apiKey.trim()))
    : Boolean(model.trim() && apiKey.trim());
  const submit = () =>
    isLocal
      ? submitElement({ provider, preset, api_key: apiKey.trim() })
      : submitElement({ provider, model: model.trim(), api_key: apiKey.trim() });

  return (
    <div className="rounded-lg border p-4 space-y-4 max-w-xl">
      <div>
        <Label>Model provider</Label>
        <select
          className="mt-1 w-full rounded-md border bg-background p-2"
          value={provider}
          onChange={(event) => chooseProvider(event.target.value)}
        >
          <option value="google">Google Gemini</option>
          <option value="openai">OpenAI</option>
          {presets.length > 0 && <option value="local">Open-weight model (local server)</option>}
        </select>
      </div>
      {isLocal ? (
        <div>
          <Label>Model preset</Label>
          <select
            className="mt-1 w-full rounded-md border bg-background p-2"
            value={preset}
            onChange={(event) => setPreset(event.target.value)}
          >
            {presets.map((item) => (
              <option key={item.id} value={item.id}>
                {item.label} ({item.model})
              </option>
            ))}
          </select>
        </div>
      ) : (
        <div>
          <Label>Model name</Label>
          <Input
            value={model}
            onChange={(event) => setModel(event.target.value)}
            placeholder="gemini-2.5-flash or gpt-4.1-mini"
          />
        </div>
      )}
      {showKey && (
        <div>
          <Label>API key</Label>
          <Input
            type="password"
            value={apiKey}
            onChange={(event) => setApiKey(event.target.value)}
            placeholder="Stored only in this browser session"
            autoComplete="off"
          />
        </div>
      )}
      <Button disabled={!ready} onClick={submit}>
        Start session
      </Button>
      <p className="text-xs text-muted-foreground">
        {showKey
          ? "The key is kept in Chainlit session memory and is not written to project files."
          : "No API key needed: this model runs on your own server."}
        {isLocal && " Presets can be added in ~/.cytonavigator/models.toml."}
      </p>
    </div>
  );
}
