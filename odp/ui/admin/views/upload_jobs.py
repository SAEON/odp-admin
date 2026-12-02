"""Admin view of dataset transfers queued for the remote repositories."""
from flask import Blueprint, flash, redirect, render_template, request, url_for

from odp.const import ODPScope
from odp.const.db import UploadJobStatus
from odp.lib.client import ODPAPIError
from odp.ui.admin.forms import UploadJobFilterForm
from odp.ui.base import api

bp = Blueprint('upload_jobs', __name__)


@bp.route('/')
@api.view(ODPScope.SUBMISSION_ADMIN)
def index():
    page = request.args.get('page', 1)
    filter_status = request.args.get('status', 'all')

    filter_form = UploadJobFilterForm(request.form, data=request.args)
    filter_form.status.choices = [('all', 'All')] + [
        (status.value, status.name.title()) for status in UploadJobStatus
    ]

    upload_jobs = api.get('/upload_job/', page=page, status=filter_status)

    return render_template(
        'upload_job_index.html',
        filter_form=filter_form,
        filter_status=filter_status,
        upload_jobs=upload_jobs,
    )


@bp.route('/<id>/retry', methods=['POST'])
@api.view(ODPScope.SUBMISSION_ADMIN)
def retry(id):
    try:
        api.put(f'/upload_job/{id}/retry', data={})
        flash('Transfer re-queued.', category='success')
    except ODPAPIError as e:
        if response := api.handle_error(e):
            return response

    return redirect(url_for('.index', status=request.args.get('status', 'all')))
