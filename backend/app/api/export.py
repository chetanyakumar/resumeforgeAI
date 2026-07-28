from typing import Optional
from fastapi import APIRouter, HTTPException, Response, status
from app.schemas.export import ExportPDFRequest, ExportDOCXRequest, ExportHTMLRequest
from app.services.tailoring_service import tailoring_service
from app.services.resume_render_service import resume_render_service
from app.services.pdf_export_service import pdf_export_service
from app.services.docx_export_service import docx_export_service

router = APIRouter(prefix="/api/export", tags=["Export"])


def _resolve_resume_data(tailoring_id: Optional[str], resume_data_override: Optional[dict]) -> dict:
    if resume_data_override:
        return resume_data_override
    if tailoring_id:
        res_obj = tailoring_service.assemble_final_resume(tailoring_id)
        return res_obj.model_dump()
    raise HTTPException(status_code=400, detail="Must provide either tailoring_id or resume_data payload.")


@router.post("/pdf")
async def export_pdf(payload: ExportPDFRequest):
    """Generate high-quality ATS-friendly PDF download."""
    try:
        data = _resolve_resume_data(payload.tailoring_id, payload.resume_data)
        pdf_bytes = pdf_export_service.generate_pdf_bytes(data, payload.template)
        filename = f"resume_{payload.template}.pdf"
        return Response(
            content=pdf_bytes,
            media_type="application/pdf",
            headers={"Content-Disposition": f'attachment; filename="{filename}"'},
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"PDF export failed: {str(e)}")


@router.post("/docx")
async def export_docx(payload: ExportDOCXRequest):
    """Generate editable Word (.docx) document download."""
    try:
        data = _resolve_resume_data(payload.tailoring_id, payload.resume_data)
        docx_bytes = docx_export_service.generate_docx_bytes(data, payload.template)
        filename = f"resume_{payload.template}.docx"
        return Response(
            content=docx_bytes,
            media_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
            headers={"Content-Disposition": f'attachment; filename="{filename}"'},
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"DOCX export failed: {str(e)}")


@router.post("/html")
async def export_html(payload: ExportHTMLRequest):
    """Render HTML string for live canvas preview / browser printing."""
    try:
        data = _resolve_resume_data(payload.tailoring_id, payload.resume_data)
        html_str = resume_render_service.render_resume_html(data, payload.template)
        return Response(content=html_str, media_type="text/html")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"HTML rendering failed: {str(e)}")
