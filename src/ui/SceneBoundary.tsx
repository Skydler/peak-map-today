import { Component, type ReactNode } from "react";

type Props = { children: ReactNode; onError: () => void };

/** Without WebGL the still images stay visible and the page keeps working. */
export default class SceneBoundary extends Component<Props> {
  state = { failed: false };

  static getDerivedStateFromError() {
    return { failed: true };
  }

  componentDidCatch() {
    this.props.onError();
  }

  render() {
    return this.state.failed ? null : this.props.children;
  }
}
