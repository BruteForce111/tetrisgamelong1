import { getServerAuthSession } from "@/lib/auth";
import Link from "next/link";
import { prisma } from "@/lib/prisma";
import type { Session } from "next-auth";

export default async function ReadingListPage() {
  const session = await getServerAuthSession();
  if (!session) {
    return (
      <div>
        <p className="mb-2">You must be signed in to view your reading list.</p>
        <Link className="text-blue-600 underline" href="/login">Go to login</Link>
      </div>
    );
  }

  const entries = await prisma.readingListEntry.findMany({
    where: { userId: (session.user as Session["user"]).id },
    include: { book: true },
    orderBy: { createdAt: "desc" },
  });

  if (entries.length === 0) {
    return <p className="text-gray-500">Your list is empty. Browse <Link href="/books" className="underline">books</Link>.</p>;
  }

  return (
    <div className="space-y-4">
      <h1 className="text-2xl font-semibold">Your Reading List</h1>
      <ul className="divide-y">
        {entries.map((e) => (
          <li key={e.id} className="py-3 flex items-center justify-between">
            <div>
              <p className="font-medium">{e.book.title}</p>
              <p className="text-sm text-gray-600">{e.book.author}</p>
            </div>
            <span className="text-xs px-2 py-1 rounded bg-gray-200 dark:bg-gray-700">{e.status}</span>
          </li>
        ))}
      </ul>
    </div>
  );
}
