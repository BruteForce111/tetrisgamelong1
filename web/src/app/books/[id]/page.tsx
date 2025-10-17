import { prisma } from "@/lib/prisma";
import { notFound } from "next/navigation";
import ReadingListControls from "./reading-list-controls";

export default async function BookPage({ params }: { params: Promise<{ id: string }> }) {
  const { id } = await params;
  const book = await prisma.book.findUnique({ where: { id } });
  if (!book) return notFound();

  return (
    <div className="space-y-4">
      <h1 className="text-2xl font-semibold">{book.title}</h1>
      <p className="text-gray-700">by {book.author}</p>
      {book.description && <p>{book.description}</p>}
      <ReadingListControls bookId={book.id} />
    </div>
  );
}
