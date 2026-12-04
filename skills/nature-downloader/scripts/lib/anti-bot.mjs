// Compatibility entry for callers that encounter a publisher verification page.
import { STATUS } from "./status-codes.mjs";

export async function handleVerification(_proxy, _target, wall = {}) {
  return {
    passed: false,
    attempted: false,
    status: wall.status || STATUS.PUBLISHER_VERIFICATION_WAITING_USER,
    method: "manual",
  };
}

export { STATUS };
