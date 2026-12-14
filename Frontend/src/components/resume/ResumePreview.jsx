import ClassicTemplate from "../../templates/ClassicTemplate";

export default function ResumePreview({ data }) {
  return (
    <div className="mx-auto w-full max-w-[820px] rounded-2xl border border-border bg-white p-6 text-neutral-900 shadow-soft sm:p-9">
      <ClassicTemplate data={data} />
    </div>
  );
}
