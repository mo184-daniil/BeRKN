import { Pool } from "pg";

const ruPool = new Pool({ connectionString: process.env.DATABASE_URL_RU });
const euPool = new Pool({ connectionString: process.env.DATABASE_URL_EU });

export function poolFor(country: string) {
  return country === "ru" ? ruPool : euPool;
}
