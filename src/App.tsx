import {
  lazy,
  Suspense,
  useCallback,
  useEffect,
  useMemo,
  useRef,
  useState,
  useSyncExternalStore,
  type CSSProperties,
} from "react";
import { biomes, sunset } from "./lib/biomes";
import { getLayout } from "./lib/layout";
import { getRotation } from "./lib/rotation";
import { createMotion } from "./scene/motion";
import CountdownTimer from "./ui/CountDownTimer";
import Mountain from "./ui/Mountain";
import RouteStop from "./ui/RouteStop";
import SceneBoundary from "./ui/SceneBoundary";

const Scene = lazy(() => import("./scene/Scene"));

// Development only: ?date=2026-08-09 shows the route that starts on that day.
// The clock is shifted, not frozen, so the countdown keeps running.
const date = import.meta.env.DEV
  ? new URLSearchParams(window.location.search).get("date")
  : null;
// Maps change at 17:00 UTC.
const clockShift = Date.parse(`${date}T17:00:00Z`) - Date.now() || 0;

function getShownRotation(now: number) {
  const { maps, nextReset } = getRotation(now + clockShift);
  return { maps, nextReset: nextReset - clockShift };
}

const reducedMotion = window.matchMedia("(prefers-reduced-motion: reduce)");
const getAspect = () => window.innerWidth / window.innerHeight;

function subscribeToMotion(update: () => void) {
  reducedMotion.addEventListener("change", update);
  return () => reducedMotion.removeEventListener("change", update);
}
function subscribeToResize(update: () => void) {
  window.addEventListener("resize", update);
  return () => window.removeEventListener("resize", update);
}

export default function App() {
  const [{ maps, nextReset }, setRotation] = useState(() =>
    getShownRotation(Date.now()),
  );
  const [selected, setSelected] = useState<number | null>(null);
  const [ready, setReady] = useState<ReadonlySet<number>>(new Set());
  const still = useSyncExternalStore(
    subscribeToMotion,
    () => reducedMotion.matches,
  );
  const aspect = useSyncExternalStore(subscribeToResize, getAspect);

  const route = useMemo(() => maps.map((key) => biomes[key]), [maps]);
  const motions = useMemo(() => maps.map(createMotion), [maps]);
  const layout = useMemo(
    () => getLayout(maps.length, aspect, selected),
    [maps, aspect, selected],
  );
  const markReady = useCallback(
    (index: number) =>
      setReady((now) => (now.has(index) ? now : new Set(now).add(index))),
    [],
  );

  const current = selected === null ? null : route[selected];
  const below = selected === null ? undefined : route[selected - 1];
  const above = selected === null ? undefined : route[selected + 1];
  const sky = current?.sky ?? sunset;

  // Whether the visitor moves around by keyboard (Tab, Enter, Space) or by pointer.
  const keyboard = useRef(false);
  useEffect(() => {
    function onKey(event: KeyboardEvent) {
      if (["Tab", "Enter", " "].includes(event.key)) keyboard.current = true;
    }
    function onPointer() {
      keyboard.current = false;
    }
    window.addEventListener("keydown", onKey, true);
    window.addEventListener("pointerdown", onPointer, true);
    return () => {
      window.removeEventListener("keydown", onKey, true);
      window.removeEventListener("pointerdown", onPointer, true);
    };
  }, []);

  useEffect(() => {
    if (selected === null) return;
    function onKeyDown(event: KeyboardEvent) {
      const step = { ArrowUp: 1, ArrowRight: 1, ArrowDown: -1, ArrowLeft: -1 }[
        event.key
      ];
      if (event.key === "Escape") {
        setSelected(null);
        // A pointer visitor has no use for the focus the island was given.
        if (!keyboard.current) (document.activeElement as HTMLElement).blur();
      }
      if (step === undefined) return;
      event.preventDefault();
      setSelected((now) =>
        now === null ? now : Math.min(maps.length - 1, Math.max(0, now + step)),
      );
    }
    window.addEventListener("keydown", onKeyDown);
    return () => window.removeEventListener("keydown", onKeyDown);
  }, [selected, maps]);

  return (
    <main
      className={current ? "scene focused" : "scene"}
      style={
        {
          "--sky-top": sky[0],
          "--sky-middle": sky[1],
          "--sky-horizon": sky[2],
          "--mountain": sky[3],
        } as CSSProperties
      }
      onClick={() => setSelected(null)}
    >
      <Mountain />
      <p className="biome-name" aria-live="polite">
        {current && <span key={current.name}>{current.name}</span>}
      </p>

      <div className="canvas" aria-hidden="true">
        <SceneBoundary onError={() => setReady(new Set())}>
          <Suspense>
            <Scene
              key={nextReset}
              biomes={route}
              layout={layout}
              motions={motions}
              sky={sky}
              still={still}
              onReady={markReady}
            />
          </Suspense>
        </SceneBoundary>
      </div>

      <header inert={current !== null}>
        <h1>PEAK</h1>
        <p>Today’s climb</p>
      </header>

      <ol aria-label="Today's biomes in climbing order">
        {route.map((biome, i) => (
          <RouteStop
            key={biome.name}
            biome={biome}
            spot={layout.route[i]}
            aspect={aspect}
            motion={motions[i]}
            drawn={ready.has(i)}
            focused={selected === i}
            onSelect={() => setSelected(i)}
          />
        ))}
      </ol>

      {current && selected !== null && (
        <nav aria-label="Climb" onClick={(event) => event.stopPropagation()}>
          {below && (
            <button className="down" onClick={() => setSelected(selected - 1)}>
              <small>Down to</small> {below.name}
            </button>
          )}
          <button className="back" onClick={() => setSelected(null)}>
            See the whole climb
          </button>
          {above && (
            <button className="up" onClick={() => setSelected(selected + 1)}>
              <small>Up to</small> {above.name}
            </button>
          )}
        </nav>
      )}

      <CountdownTimer
        deadline={nextReset}
        onComplete={(now) => {
          setSelected(null);
          setReady(new Set());
          setRotation(getShownRotation(now));
        }}
      />
      <footer>
        Unofficial fan site. <a href="/credits.txt">Schedule from PEAK Wiki</a>
      </footer>
    </main>
  );
}
