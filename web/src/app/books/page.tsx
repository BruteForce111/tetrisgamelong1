import { getServerAuthSession } from "@/lib/auth";
import Link from "next/link";

export default async function BooksIndexPage({ searchParams }: { searchParams?: Promise<{ q?: string }> }) {
  const session = await getServerAuthSession();
  if (!session) {
    return (
      <div>
        <p className="mb-2">You must be signed in to view books.</p>
        <Link className="text-blue-600 underline" href="/login">Go to login</Link>
      </div>
    );
  }

  const params = (await searchParams) ?? {};
  const q = params.q ?? "";

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <h1 className="text-2xl font-semibold">Books</h1>
        <Link href="/books/new" className="bg-blue-600 text-white px-3 py-2 rounded">Add Book</Link>
      </div>
      <form className="flex gap-2" method="get">
        <input
          type="text"
          name="q"
          placeholder="Search by title or author"
          defaultValue={q}
          className="border rounded px-3 py-2 w-full max-w-md"
        />
        <button className="border px-4 py-2 rounded" type="submit">Search</button>
      </form>
      <BooksList q={q} />
    </div>
  );
}

async function BooksList({ q }: { q: string }) {
  const { prisma } = await import("@/lib/prisma");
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

  if (books.length === 0) {
    return <p className="text-gray-500">No books yet. Add the first one!</p>;
  }

  return (
    <ul className="divide-y">
      {books.map((b) => (
        <li key={b.id} className="py-3">
          <div className="flex items-center justify-between">
            <div>
              <p className="font-medium">{b.title}</p>
              <p className="text-sm text-gray-600">{b.author}</p>
            </div>
            <Link href={`/books/${b.id}`} className="text-blue-600 underline">View</Link>
          </div>
        </li>
      ))}
    </ul>
  );
}
