import { useForm } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";
import { z } from "zod";
import { toast } from "sonner";

import { PageHeader } from "@/components/common/PageHeader";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { Button } from "@/components/ui/button";
import { Slider } from "@/components/ui/slider";
import { Switch } from "@/components/ui/switch";
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from "@/components/ui/select";
import {
  Form,
  FormControl,
  FormDescription,
  FormField,
  FormItem,
  FormLabel,
} from "@/components/ui/form";

// ─── Detector Schema ──────────────────────────────────────────────────────────

const detectorSchema = z.object({
  confidence: z.number().min(0).max(1),
  inferEvery: z.number().min(1).max(10),
  model: z.string(),
  device: z.enum(["cuda:0", "cpu"]),
});

const trackerSchema = z.object({
  threshold: z.number().min(0.1).max(0.9),
  maxAge: z.number().min(1).max(120),
});

const counterSchema = z.object({
  mode: z.enum(["polygon", "zone", "line"]),
});

const cameraSchema = z.object({
  width: z.number().min(320).max(3840),
  height: z.number().min(240).max(2160),
  fps: z.number().min(1).max(120),
  depth: z.boolean(),
});

const redisSchema = z.object({
  host: z.string(),
  port: z.number().min(1).max(65535),
  eventsChannel: z.string(),
  controlChannel: z.string(),
});

const settingsSchema = z.object({
  detector: detectorSchema,
  tracker: trackerSchema,
  counter: counterSchema,
  camera: cameraSchema,
  redis: redisSchema,
});

type SettingsValues = z.infer<typeof settingsSchema>;

const defaultValues: SettingsValues = {
  detector: {
    confidence: 0.5,
    inferEvery: 1,
    model: "pyfarm_detection_v1.onnx",
    device: "cuda:0",
  },
  tracker: {
    threshold: 0.5,
    maxAge: 30,
  },
  counter: {
    mode: "polygon",
  },
  camera: {
    width: 1280,
    height: 720,
    fps: 30,
    depth: true,
  },
  redis: {
    host: "localhost",
    port: 6379,
    eventsChannel: "counter.events",
    controlChannel: "counter.control",
  },
};

function SectionCard({
  title,
  description,
  children,
}: {
  title: string;
  description?: string;
  children: React.ReactNode;
}) {
  return (
    <Card>
      <CardHeader className="pb-3">
        <CardTitle className="text-base">{title}</CardTitle>
        {description && (
          <CardDescription className="text-xs">{description}</CardDescription>
        )}
      </CardHeader>
      <CardContent className="space-y-4">{children}</CardContent>
    </Card>
  );
}

export default function SettingsPage() {
  const form = useForm<SettingsValues>({
    resolver: zodResolver(settingsSchema),
    defaultValues,
  });

  function onSubmit(values: SettingsValues) {
    console.log("Settings saved:", values);
    toast.success("Settings saved (local mock)");
    // TODO: persist to API when /settings endpoint is available
  }

  return (
    <div className="p-6 space-y-6 max-w-4xl mx-auto">
      <PageHeader
        title="Settings"
        description="Configure the detection pipeline and system parameters"
      />

      <Form {...form}>
        <form onSubmit={form.handleSubmit(onSubmit)} className="space-y-6">
          {/* Detector */}
          <SectionCard title="Detector" description="YOLO model and inference parameters">
            <FormField
              control={form.control}
              name="detector.confidence"
              render={({ field }) => (
                <FormItem>
                  <FormLabel>Confidence Threshold: {field.value.toFixed(2)}</FormLabel>
                  <FormControl>
                    <Slider
                      min={0}
                      max={1}
                      step={0.05}
                      value={[field.value]}
                      onValueChange={([v]) => field.onChange(v)}
                    />
                  </FormControl>
                  <FormDescription className="text-xs">
                    Minimum confidence score to accept a detection
                  </FormDescription>
                </FormItem>
              )}
            />

            <FormField
              control={form.control}
              name="detector.inferEvery"
              render={({ field }) => (
                <FormItem>
                  <FormLabel>Infer Every N Frames: {field.value}</FormLabel>
                  <FormControl>
                    <Slider
                      min={1}
                      max={10}
                      step={1}
                      value={[field.value]}
                      onValueChange={([v]) => field.onChange(v)}
                    />
                  </FormControl>
                  <FormDescription className="text-xs">
                    Run inference every N frames (1 = every frame)
                  </FormDescription>
                </FormItem>
              )}
            />

            <FormField
              control={form.control}
              name="detector.model"
              render={({ field }) => (
                <FormItem>
                  <FormLabel>Model</FormLabel>
                  <FormControl>
                    <Input {...field} />
                  </FormControl>
                  <FormDescription className="text-xs">
                    ONNX model file name in the models directory
                  </FormDescription>
                </FormItem>
              )}
            />

            <FormField
              control={form.control}
              name="detector.device"
              render={({ field }) => (
                <FormItem>
                  <FormLabel>Device</FormLabel>
                  <Select onValueChange={field.onChange} defaultValue={field.value}>
                    <FormControl>
                      <SelectTrigger>
                        <SelectValue />
                      </SelectTrigger>
                    </FormControl>
                    <SelectContent>
                      <SelectItem value="cuda:0">CUDA (GPU)</SelectItem>
                      <SelectItem value="cpu">CPU</SelectItem>
                    </SelectContent>
                  </Select>
                  <FormDescription className="text-xs">
                    Inference device (CUDA GPU or CPU fallback)
                  </FormDescription>
                </FormItem>
              )}
            />
          </SectionCard>

          {/* Tracker */}
          <SectionCard title="Tracker" description="ByteTrack object tracking parameters">
            <FormField
              control={form.control}
              name="tracker.threshold"
              render={({ field }) => (
                <FormItem>
                  <FormLabel>Track Threshold: {field.value.toFixed(2)}</FormLabel>
                  <FormControl>
                    <Slider
                      min={0.1}
                      max={0.9}
                      step={0.05}
                      value={[field.value]}
                      onValueChange={([v]) => field.onChange(v)}
                    />
                  </FormControl>
                  <FormDescription className="text-xs">
                    Detection confidence threshold for tracking
                  </FormDescription>
                </FormItem>
              )}
            />

            <FormField
              control={form.control}
              name="tracker.maxAge"
              render={({ field }) => (
                <FormItem>
                  <FormLabel>Max Track Age: {field.value} frames</FormLabel>
                  <FormControl>
                    <Slider
                      min={1}
                      max={120}
                      step={1}
                      value={[field.value]}
                      onValueChange={([v]) => field.onChange(v)}
                    />
                  </FormControl>
                  <FormDescription className="text-xs">
                    Maximum frames to keep a lost track alive
                  </FormDescription>
                </FormItem>
              )}
            />
          </SectionCard>

          {/* Counter */}
          <SectionCard title="Counter" description="Counting zone configuration">
            <FormField
              control={form.control}
              name="counter.mode"
              render={({ field }) => (
                <FormItem>
                  <FormLabel>Mode</FormLabel>
                  <Select onValueChange={field.onChange} defaultValue={field.value}>
                    <FormControl>
                      <SelectTrigger>
                        <SelectValue />
                      </SelectTrigger>
                    </FormControl>
                    <SelectContent>
                      <SelectItem value="polygon">Polygon Zone</SelectItem>
                      <SelectItem value="zone">Simple Zone</SelectItem>
                      <SelectItem value="line">Line Crossing</SelectItem>
                    </SelectContent>
                  </Select>
                  <FormDescription className="text-xs">
                    Counting strategy for the vision pipeline
                  </FormDescription>
                </FormItem>
              )}
            />
          </SectionCard>

          {/* Camera */}
          <SectionCard title="Camera" description="Intel RealSense D400 configuration">
            <div className="grid grid-cols-2 gap-4">
              <FormField
                control={form.control}
                name="camera.width"
                render={({ field }) => (
                  <FormItem>
                    <FormLabel>Width</FormLabel>
                    <FormControl>
                      <Input
                        type="number"
                        {...field}
                        onChange={(e) => field.onChange(Number(e.target.value))}
                      />
                    </FormControl>
                  </FormItem>
                )}
              />
              <FormField
                control={form.control}
                name="camera.height"
                render={({ field }) => (
                  <FormItem>
                    <FormLabel>Height</FormLabel>
                    <FormControl>
                      <Input
                        type="number"
                        {...field}
                        onChange={(e) => field.onChange(Number(e.target.value))}
                      />
                    </FormControl>
                  </FormItem>
                )}
              />
            </div>

            <FormField
              control={form.control}
              name="camera.fps"
              render={({ field }) => (
                <FormItem>
                  <FormLabel>Capture FPS: {field.value}</FormLabel>
                  <FormControl>
                    <Slider
                      min={1}
                      max={120}
                      step={1}
                      value={[field.value]}
                      onValueChange={([v]) => field.onChange(v)}
                    />
                  </FormControl>
                </FormItem>
              )}
            />

            <FormField
              control={form.control}
              name="camera.depth"
              render={({ field }) => (
                <FormItem className="flex items-center justify-between rounded-lg border p-3">
                  <div className="space-y-0.5">
                    <FormLabel className="text-sm">Depth Stream</FormLabel>
                    <FormDescription className="text-xs">
                      Enable depth sensing alongside color stream
                    </FormDescription>
                  </div>
                  <FormControl>
                    <Switch
                      checked={field.value}
                      onCheckedChange={field.onChange}
                    />
                  </FormControl>
                </FormItem>
              )}
            />
          </SectionCard>

          {/* Redis */}
          <SectionCard title="Redis" description="Message broker connection">
            <div className="grid grid-cols-2 gap-4">
              <FormField
                control={form.control}
                name="redis.host"
                render={({ field }) => (
                  <FormItem>
                    <FormLabel>Host</FormLabel>
                    <FormControl>
                      <Input {...field} />
                    </FormControl>
                  </FormItem>
                )}
              />
              <FormField
                control={form.control}
                name="redis.port"
                render={({ field }) => (
                  <FormItem>
                    <FormLabel>Port</FormLabel>
                    <FormControl>
                      <Input
                        type="number"
                        {...field}
                        onChange={(e) => field.onChange(Number(e.target.value))}
                      />
                    </FormControl>
                  </FormItem>
                )}
              />
            </div>

            <FormField
              control={form.control}
              name="redis.eventsChannel"
              render={({ field }) => (
                <FormItem>
                  <FormLabel>Events Channel</FormLabel>
                  <FormControl>
                    <Input {...field} />
                  </FormControl>
                </FormItem>
              )}
            />

            <FormField
              control={form.control}
              name="redis.controlChannel"
              render={({ field }) => (
                <FormItem>
                  <FormLabel>Control Channel</FormLabel>
                  <FormControl>
                    <Input {...field} />
                  </FormControl>
                </FormItem>
              )}
            />
          </SectionCard>

          <div className="flex justify-end gap-3">
            <Button
              type="button"
              variant="outline"
              onClick={() => form.reset(defaultValues)}
            >
              Reset to Defaults
            </Button>
            <Button type="submit">Save Settings</Button>
          </div>
        </form>
      </Form>
    </div>
  );
}
