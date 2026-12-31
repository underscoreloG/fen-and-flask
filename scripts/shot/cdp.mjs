// A minimal DevTools-protocol client on Node's own WebSocket.
const CALL_TIMEOUT_MS = 15_000;

export const sleep = (ms) => new Promise((done) => setTimeout(done, ms));

// Rejects with `what` when the promise takes longer than ms.
export function withTimeout(promise, ms, what) {
  let timer;
  const late = new Promise((_, failed) => {
    timer = setTimeout(() => failed(new Error(`${what} took longer than ${ms / 1000} s`)), ms);
  });
  return Promise.race([promise, late]).finally(() => clearTimeout(timer));
}

// Connects to the browser itself; pages are reached through their sessionId, so Browser.close
// still works when a page hangs.
export async function connect(url) {
  const socket = new WebSocket(url);
  const pending = new Map();
  const listeners = new Set();
  let lastId = 0;

  socket.onmessage = ({ data }) => {
    const m = JSON.parse(data);
    if (m.id === undefined) {
      for (const f of listeners) f(m);
      return;
    }
    const call = pending.get(m.id);
    pending.delete(m.id);
    if (m.error) call?.failed(new Error(`${call.method}: ${m.error.message}`));
    else call?.done(m.result);
  };
  socket.onclose = () => {
    for (const { failed, method } of pending.values()) failed(new Error(`${method}: the browser closed the connection`));
    pending.clear();
  };
  const opened = new Promise((done, failed) => {
    socket.onopen = done;
    socket.onerror = () => failed(new Error(`no DevTools connection at ${url}`));
  });
  await withTimeout(opened, CALL_TIMEOUT_MS, 'the DevTools connection');

  return {
    send(method, params = {}, sessionId) {
      if (socket.readyState !== WebSocket.OPEN) return Promise.reject(new Error(`${method}: the browser connection is closed`));
      const id = ++lastId;
      const answer = new Promise((done, failed) => {
        pending.set(id, { done, failed, method });
        socket.send(JSON.stringify({ id, method, params, sessionId }));
      });
      return withTimeout(answer, CALL_TIMEOUT_MS, method).finally(() => pending.delete(id));
    },
    // f gets every event message: { method, params, sessionId }.
    onEvent: (f) => listeners.add(f),
    offEvent: (f) => listeners.delete(f),
    close: () => socket.close(),
  };
}
