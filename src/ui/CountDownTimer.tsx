import { useState, useEffect } from "react";

type CountdownTimerProps = {
  deadline: number;
  onComplete: (now: number) => void;
  className?: string;
};
export default function CountdownTimer({
  deadline,
  onComplete,
  className,
}: CountdownTimerProps) {
  const [now, setNow] = useState(Date.now);

  useEffect(() => {
    function tick() {
      const time = Date.now();
      setNow(time);
      if (time >= deadline) onComplete(time);
    }

    const interval = setInterval(tick, 1000);
    document.addEventListener("visibilitychange", tick);
    return () => {
      clearInterval(interval);
      document.removeEventListener("visibilitychange", tick);
    };
  }, [deadline, onComplete]);

  const totalSeconds = Math.max(0, Math.ceil((deadline - now) / 1000));
  const hours = Math.floor(totalSeconds / 3600);
  const minutes = Math.floor((totalSeconds % 3600) / 60);
  const seconds = totalSeconds % 60;
  return (
    <div className={className}>
      {hours.toString().padStart(2, "0")}:{minutes.toString().padStart(2, "0")}:
      {seconds.toString().padStart(2, "0")}
    </div>
  );
}
