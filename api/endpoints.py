from fastapi import APIRouter, Depends, HTTPException, Security
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy.orm import selectinload
from typing import List

from database import get_db
import models.models as models
import schemas.schemas as schemas
from services.geo import calculate_distance
from core.security import get_api_key

router = APIRouter(dependencies=[Depends(get_api_key)])

@router.get("/buildings/{building_id}/organizations", response_model=List[schemas.OrganizationRead])
async def get_orgs_by_building(building_id: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(models.Organization)
        .where(models.Organization.building_id == building_id)
        .options(
            selectinload(models.Organization.building),
            selectinload(models.Organization.phones),
            selectinload(models.Organization.activities)
        )
    )
    return result.scalars().all()

@router.get("/organizations/search", response_model=List[schemas.OrganizationRead])
async def search_organizations_by_name(name: str, db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(models.Organization)
        .where(models.Organization.name.ilike(f"%{name}%"))
        .options(
            selectinload(models.Organization.building),
            selectinload(models.Organization.phones),
            selectinload(models.Organization.activities)
        )
    )
    return result.scalars().all()

@router.get("/activities/{activity_id}/organizations", response_model=List[schemas.OrganizationRead])
async def get_orgs_by_activity(activity_id: int, db: AsyncSession = Depends(get_db)):
    activity_ids = [activity_id]
    children = await db.execute(select(models.Activity.id).where(models.Activity.parent_id == activity_id))
    child_ids = children.scalars().all()
    activity_ids.extend(child_ids)
    
    if child_ids:
        grandchildren = await db.execute(select(models.Activity.id).where(models.Activity.parent_id.in_(child_ids)))
        activity_ids.extend(grandchildren.scalars().all())

    result = await db.execute(
        select(models.Organization)
        .join(models.Organization.activities)
        .where(models.Activity.id.in_(set(activity_ids)))
        .options(
            selectinload(models.Organization.building),
            selectinload(models.Organization.phones),
            selectinload(models.Organization.activities)
        )
    )
    return result.scalars().unique().all()

@router.get("/organizations/search/radius", response_model=List[schemas.OrganizationRead])
async def search_by_radius(lat: float, lon: float, radius_km: float, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(models.Building))
    buildings = result.scalars().all()
    
    nearby_building_ids = [
        b.id for b in buildings 
        if calculate_distance(lat, lon, b.latitude, b.longitude) <= radius_km
    ]
    
    orgs = await db.execute(
        select(models.Organization)
        .where(models.Organization.building_id.in_(nearby_building_ids))
        .options(
            selectinload(models.Organization.building),
            selectinload(models.Organization.phones),
            selectinload(models.Organization.activities)
        )
    )
    return orgs.scalars().all()

@router.get("/organizations/{org_id}", response_model=schemas.OrganizationRead)
async def get_organization(org_id: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(models.Organization)
        .where(models.Organization.id == org_id)
        .options(
            selectinload(models.Organization.building),
            selectinload(models.Organization.phones),
            selectinload(models.Organization.activities)
        )
    )
    org = result.scalar_one_or_none()
    if not org:
        raise HTTPException(status_code=404, detail="Organization not found")
    return org