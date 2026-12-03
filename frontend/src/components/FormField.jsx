export default function FormField({label, error, ...inputProps}) {
    return (
        <div className="form-group">
            <label><span>{label}</span><input {...inputProps} aria-invalid={!!error} /></label>
            {error && <span className="field-error">{error}</span>}
        </div>
    );
}