import { getServerAuthSession } from "@/lib/auth";
import { prisma } from "@/lib/prisma";
import { NextResponse } from "next/server";

export async function GET(req: Request) {
  const { searchParams } = new URL(req.url);
  const q = (searchParams.get("q") ?? "").toLowerCase();
  const books = await prisma.book.findMany({
    where: q
      ? {
          OR: [
            { title: { contains: q } },
            { author: { contains: q } },
          ],
        }
      : undefined,
    orderBy: { createdAt: "desc" },
  });
  return NextResponse.json({ books });
}

export async function POST(req: Request) {
  const session = await getServerAuthSession();
  if (!session) return NextResponse.json({ error: "Unauthorized" }, { status: 401 });
  const body = await req.json();
  const { title, author, description } = body ?? {};
  if (!title || !author) {
    return NextResponse.json({ error: "Missing fields" }, { status: 400 });
  }
  const book = await prisma.book.create({ data: { title, author, description } });
  return NextResponse.json({ book }, { status: 201 });
}
