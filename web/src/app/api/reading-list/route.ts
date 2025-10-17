import { getServerAuthSession } from "@/lib/auth";
import { prisma } from "@/lib/prisma";
import { NextResponse } from "next/server";
import type { Session } from "next-auth";

export async function GET(req: Request) {
  const session = await getServerAuthSession();
  const { searchParams } = new URL(req.url);
  const bookId = searchParams.get("bookId");

  if (!session) return NextResponse.json({ error: "Unauthorized" }, { status: 401 });

  if (!bookId) return NextResponse.json({ status: null });

  const entry = await prisma.readingListEntry.findUnique({
    where: { userId_bookId: { userId: (session.user as Session["user"]).id, bookId } },
    select: { status: true },
  });
  return NextResponse.json({ status: entry?.status ?? null });
}

export async function POST(req: Request) {
  const session = await getServerAuthSession();
  if (!session) return NextResponse.json({ error: "Unauthorized" }, { status: 401 });

  const body = await req.json();
  const { bookId, status } = (body ?? {}) as { bookId?: string; status?: "PLANNED" | "CURRENTLY_READING" | "COMPLETED" };
  if (!bookId || !status) return NextResponse.json({ error: "Missing fields" }, { status: 400 });

  const result = await prisma.readingListEntry.upsert({
    where: { userId_bookId: { userId: (session.user as Session["user"]).id, bookId } },
    create: { userId: (session.user as Session["user"]).id, bookId, status },
    update: { status },
  });
  return NextResponse.json({ entry: result });
}
