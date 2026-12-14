import Input from "./Input";
import Button from "./Button";

export default function Form({
  fields,
  values,
  setValues,
  onSubmit,
  buttonText,
  loading = false,
}) {
  return (
    <form className="space-y-4" onSubmit={onSubmit}>
      {fields.map((field) => (
        <Input
          key={field.name}
          name={field.name}
          label={field.label || field.placeholder}
          type={field.type}
          placeholder={field.placeholder}
          autoComplete={field.autoComplete}
          value={values[field.name] ?? ""}
          required={field.required ?? true}
          onChange={(e) =>
            setValues({
              ...values,
              [field.name]: e.target.value,
            })
          }
        />
      ))}

      <Button className="w-full" loading={loading}>
        {buttonText}
      </Button>
    </form>
  );
}
