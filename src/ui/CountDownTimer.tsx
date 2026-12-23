import { useEffect, useState } from "react";

type CountdownTimerProps = {
  deadline: number;
  onComplete: (now: number) => void;
};
export default function CountdownTimer({
  deadline,
  onComplete,
}: CountdownTimerProps) {
  const [now, setNow] = useState(Date.now);

  useEffect(() => {
    const update = () => {
      const currentTime = Date.now();
      setNow(currentTime);
      if (currentTime >= deadline) onComplete(currentTime);
    };
    const intervalId = setInterval(update, 1000);
    document.addEventListener("visibilitychange", update);
    return () => {
      clearInterval(intervalId);
      document.removeEventListener("visibilitychange", update);
    };
  }, [deadline, onComplete]);

  // Round up so that the timer shows 00:00:00 only at the reset.
  const totalSeconds = Math.max(0, Math.ceil((deadline - now) / 1000));
  const hours = Math.floor(totalSeconds / 3600);
  const minutes = Math.floor((totalSeconds % 3600) / 60);
  const seconds = totalSeconds % 60;
  const digits = [hours, minutes, seconds]
    .map((value) => String(value).padStart(2, "0"))
    .join(":");
  return (
    <section className="countdown">
      <p>New map in</p>
      <div
        role="timer"
        aria-label={`${hours} hours, ${minutes} minutes, ${seconds} seconds`}
      >
        {/* The font has digits of different widths, so each gets a fixed cell. */}
        {[...digits].map((digit, i) => (
          <span
            key={i}
            aria-hidden="true"
            className={digit === ":" ? "colon" : ""}
          >
            {digit}
          </span>
        ))}
      </div>
    </section>
  );
}
