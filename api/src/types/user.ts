import type { UUID } from "crypto";

export interface User {
  id: string;
  username: string;
  email: string;
  password: string;
  role: string | {
    id: UUID;
    name: string;
  };
}
