/** The plan or content cannot be rendered. Retrying will not help, so the job fails straight away. */
export class RenderError extends Error {
  name = "RenderError";
}
