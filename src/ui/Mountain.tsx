/** The one landmark behind the route: a rough paper cutout of the peak. */
export default function Mountain() {
  return (
    <svg
      className="mountain"
      viewBox="0 0 1600 700"
      preserveAspectRatio="none"
      aria-hidden="true"
    >
      <path
        opacity=".38"
        d="M0 560 90 512l64 14 92-74 58 9 87-66 71 25 60-49 103 47 77-31 98 68 122-20 76 58 160-31 122 46 130-39 190 77v170H0Z"
      />
      <path
        opacity=".8"
        d="M250 700 372 611l48-6 74-79 61-14 66-92 47-8 58-83 71-27 41-79 63-31 38-74 47-22 29-61 34-15 21-19 31 26 40 13 27 64 52 34 23 70 59 39 34 83 71 46 38 78 77 53 60 93 64 41 101 86v160Z"
      />
      <path d="M0 700v-46l121-23 143 19 167-34 189 30 217-25 202 28 180-31 206 27 175-23v78Z" />
    </svg>
  );
}
