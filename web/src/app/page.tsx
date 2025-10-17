import Link from "next/link";

export default function Home() {
  return (
    <div className="space-y-6">
      <h1 className="text-3xl font-semibold">Welcome to Book Club</h1>
      <p className="text-gray-700">Browse books, track your reading, and join the club.</p>
      <div className="flex gap-3">
        <Link href="/books" className="bg-blue-600 text-white px-4 py-2 rounded">View Books</Link>
        <Link href="/reading-list" className="border px-4 py-2 rounded">Your Reading List</Link>
      </div>
    </div>
  );
}
